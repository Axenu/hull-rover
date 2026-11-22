"""Tests for everything that can run without hardware.
Run from software/:   python3 -m unittest discover -s tests -v
"""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "firmware"))

import fw_logic as fw  # noqa: E402
from common.protocol import Command, Telemetry, clamp, seq_newer  # noqa: E402
from ground.mapping import ControlMapper, arcade_to_tank, deadzone, expo, trigger01  # noqa: E402
from rover.pico_link import format_command, parse_telemetry  # noqa: E402
from rover.supervisor import PicoCommand, SensorState, Supervisor, SupervisorConfig  # noqa: E402
from tools.motor_test import Sample, counts_to_rpm, motor_tuple, ramp_duty, stop_time, summarize  # noqa: E402


class TestProtocol(unittest.TestCase):
    def test_roundtrip(self):
        c = Command(seq=7, drive_l=0.5, drive_r=-0.25, brush_l=0.3, brush_r=-0.3, thrust=0.8, led=0.4, armed=True)
        d = Command.decode(c.encode())
        self.assertEqual(d, c.clamped())

    def test_clamping_and_garbage(self):
        d = Command.decode(b'{"v":1,"seq":1,"drive_l":5,"thrust":-3,"led":"x","armed":"yes"}')
        self.assertEqual(d.drive_l, 1.0)
        self.assertEqual(d.thrust, 0.0)
        self.assertEqual(d.led, 0.0)
        self.assertFalse(d.armed)          # only a real JSON true arms
        self.assertIsNone(Command.decode(b"not json"))
        self.assertIsNone(Command.decode(b'{"v":2,"seq":1}'))
        self.assertIsNone(Command.decode(b"[1,2]"))
        self.assertIsNone(Command.decode(b"x" * 5000))

    def test_nan_is_safe(self):
        self.assertEqual(clamp(float("nan"), -1, 1), 0.0)
        self.assertEqual(clamp(float("inf"), -1, 1), 0.0)

    def test_seq_wrap(self):
        self.assertTrue(seq_newer(1, 0))
        self.assertFalse(seq_newer(0, 1))
        self.assertTrue(seq_newer(2, 0xFFFFFFFF))
        self.assertFalse(seq_newer(5, 5))

    def test_telemetry_nan_roundtrip(self):
        t = Telemetry(seq=3, bus_v=23.9, leak=True)
        d = Telemetry.decode(t.encode())
        self.assertEqual(d.bus_v, 23.9)
        self.assertTrue(d.leak)
        self.assertTrue(math.isnan(d.bus_a))


class TestFirmwareLogic(unittest.TestCase):
    def test_parse_valid(self):
        kind, seq, out = fw.parse_command("C,12,500,-500,0,0,1700,250")
        self.assertEqual((kind, seq), ("C", 12))
        self.assertEqual(out.motors, (500, -500, 0, 0))
        self.assertEqual((out.esc_us, out.led), (1700, 250))
        self.assertTrue(out.enable)

    def test_parse_clamps(self):
        _, _, out = fw.parse_command("C,1,5000,-5000,0,0,3000,9999")
        self.assertEqual(out.motors[:2], (1000, -1000))
        self.assertEqual((out.esc_us, out.led), (1900, 1000))
        _, _, out = fw.parse_command("C,1,0,0,0,0,10,0")
        self.assertEqual(out.esc_us, 1100)
        self.assertFalse(out.enable)       # no motor commanded -> drivers asleep

    def test_parse_invalid(self):
        for bad in ("", "C,1,2", "X,1,0,0,0,0,1500,0", "C,a,0,0,0,0,1500,0"):
            self.assertIsNone(fw.parse_command(bad))
        self.assertEqual(fw.parse_command("S"), ("S",))

    def test_watchdog(self):
        ctl = fw.Controller()
        self.assertEqual(ctl.outputs(0), fw.SAFE)
        ctl.feed_line("C,1,800,800,0,0,1700,0", 1000)
        self.assertEqual(ctl.outputs(1200).motors, (800, 800, 0, 0))
        self.assertEqual(ctl.outputs(1000 + fw.CMD_TIMEOUT_MS + 1), fw.SAFE)
        ctl.feed_line("C,2,800,800,0,0,1700,0", 2000)
        ctl.feed_line("S", 2010)
        self.assertEqual(ctl.outputs(2020), fw.SAFE)

    def test_bad_line_does_not_refresh_watchdog(self):
        ctl = fw.Controller()
        ctl.feed_line("C,1,800,800,0,0,1700,0", 0)
        ctl.feed_line("garbage", 250)
        self.assertEqual(ctl.outputs(fw.CMD_TIMEOUT_MS + 1), fw.SAFE)

    def test_telemetry_format_parses_on_pi(self):
        line = fw.format_telemetry(5, 100, -20, 1500, 900, True, False, 12)
        t = parse_telemetry(line)
        self.assertEqual((t.seq, t.enc_l, t.enc_r, t.i_l_ma, t.age_ms), (5, 100, -20, 1500, 12))
        self.assertTrue(t.fault)
        self.assertFalse(t.leak)

    def test_pi_command_parses_on_pico(self):
        line = format_command(42, PicoCommand((100, -100, 300, -300), 1650, 500))
        kind, seq, out = fw.parse_command(line)
        self.assertEqual((kind, seq, out.motors, out.esc_us, out.led), ("C", 42, (100, -100, 300, -300), 1650, 500))


class TestSupervisor(unittest.TestCase):
    def armed_cmd(self, seq=1, **kw):
        base = dict(seq=seq, drive_l=0.5, drive_r=0.5, brush_l=0.4, brush_r=-0.4, thrust=1.0, led=0.5, armed=True)
        base.update(kw)
        return Command(**base)

    def test_no_command_is_safe(self):
        s = Supervisor()
        out = s.step(0.0, SensorState())
        self.assertEqual((out.motors, out.esc_us, out.led), ((0, 0, 0, 0), 1500, 0))
        self.assertEqual(s.failsafe, "link timeout")

    def test_armed_passthrough_and_thrust_ramp(self):
        s = Supervisor(SupervisorConfig(thrust_rate_up=1.0))
        s.on_command(self.armed_cmd(), 0.0)
        s.step(0.0, SensorState())
        out = s.step(0.1, SensorState())
        self.assertEqual(out.motors, (500, 500, 400, -400))
        self.assertAlmostEqual(s.thrust_out, 0.1, places=6)     # ramping, not full
        self.assertGreater(out.esc_us, 1500)

    def test_disarmed_keeps_lights_only(self):
        s = Supervisor()
        s.on_command(self.armed_cmd(armed=False), 0.0)
        out = s.step(0.0, SensorState())
        self.assertEqual((out.motors, out.esc_us, out.led), ((0, 0, 0, 0), 1500, 500))

    def test_timeout(self):
        s = Supervisor(SupervisorConfig(cmd_timeout_s=0.5))
        s.on_command(self.armed_cmd(), 0.0)
        self.assertNotEqual(s.step(0.1, SensorState()).motors, (0, 0, 0, 0))
        out = s.step(0.7, SensorState())
        self.assertEqual(out.motors, (0, 0, 0, 0))
        self.assertEqual(s.failsafe, "link timeout")

    def test_leak_latches_until_disarm(self):
        s = Supervisor()
        s.on_command(self.armed_cmd(seq=1), 0.0)
        s.step(0.0, SensorState(leak=True))
        self.assertEqual(s.failsafe, "leak")
        s.on_command(self.armed_cmd(seq=2), 0.1)
        self.assertEqual(s.step(0.1, SensorState(leak=False)).motors, (0, 0, 0, 0))  # still latched
        s.on_command(self.armed_cmd(seq=3, armed=False), 0.2)                          # operator disarms
        s.step(0.2, SensorState())
        s.on_command(self.armed_cmd(seq=4), 0.3)
        self.assertEqual(s.step(0.3, SensorState()).motors, (500, 500, 400, -400))

    def test_current_limiter(self):
        s = Supervisor(SupervisorConfig(bus_current_limit_a=10.0, thrust_rate_up=100))
        seq = 0
        for i in range(20):
            seq += 1
            s.on_command(self.armed_cmd(seq=seq), i * 0.05)
            s.step(i * 0.05, SensorState(bus_a=20.0))          # 100 % over the limit
        self.assertLess(s.thrust_scale, 0.5)
        self.assertGreaterEqual(s.thrust_scale, s.cfg.limiter_min)

    def test_old_seq_rejected_but_accepted_after_timeout(self):
        s = Supervisor()
        self.assertTrue(s.on_command(self.armed_cmd(seq=100), 0.0))
        self.assertFalse(s.on_command(self.armed_cmd(seq=5), 0.1))
        self.assertTrue(s.on_command(self.armed_cmd(seq=5), 1.0))   # ground restarted

    def test_esc_direction(self):
        s = Supervisor(SupervisorConfig(esc_direction=-1))
        self.assertLess(s.esc_pulse(1.0), 1500)
        self.assertEqual(s.esc_pulse(0.0), 1500)


class TestMapping(unittest.TestCase):
    def test_helpers(self):
        self.assertEqual(deadzone(0.05), 0.0)
        self.assertAlmostEqual(deadzone(1.0), 1.0)
        self.assertAlmostEqual(expo(1.0), 1.0)
        self.assertEqual(trigger01(-1.0), 0.0)
        self.assertEqual(trigger01(1.0), 1.0)
        self.assertEqual(arcade_to_tank(1.0, 1.0), (1.0, 0.0))
        l, r = arcade_to_tank(0.0, 0.5)
        self.assertEqual((l, r), (0.5, -0.5))

    def test_arm_requires_trigger_released(self):
        m = ControlMapper()
        c = m.update({"rt": 1.0}, {"start"})
        self.assertFalse(c.armed)
        m.update({"rt": -1.0}, set())
        c = m.update({"rt": -1.0}, {"start"})
        self.assertTrue(c.armed)
        c = m.update({"rt": -1.0}, {"b"})
        self.assertFalse(c.armed)

    def test_gamepad_loss_disarms(self):
        m = ControlMapper()
        m.update({"rt": -1.0}, {"start"})
        c = m.update({}, set(), connected=False)
        self.assertFalse(c.armed)
        self.assertEqual((c.drive_l, c.thrust), (0.0, 0.0))

    def test_brushes_counter_rotate(self):
        m = ControlMapper()
        c = m.update({}, {"x"})
        self.assertAlmostEqual(c.brush_l, -c.brush_r)
        self.assertGreater(c.brush_l, 0)
        c = m.update({}, {"x"})            # held, not a new press: stays on
        self.assertGreater(c.brush_l, 0)

    def test_forward_stick(self):
        m = ControlMapper()
        c = m.update({"ly": -1.0, "rx": 0.0}, set())
        self.assertAlmostEqual(c.drive_l, 1.0)
        self.assertAlmostEqual(c.drive_r, 1.0)


class TestMotorTestTool(unittest.TestCase):
    def test_rpm(self):
        self.assertAlmostEqual(counts_to_rpm(3000, 2.0, 3000), 30.0)
        self.assertIsNone(counts_to_rpm(100, 1.0, None))

    def test_ramp(self):
        self.assertEqual(ramp_duty(1.0, -0.1, 2), 0.0)
        self.assertAlmostEqual(ramp_duty(1.0, 0.25, 2), 0.5)
        self.assertEqual(ramp_duty(-0.6, 1.0, 2), -0.6)
        self.assertAlmostEqual(ramp_duty(1.0, 2.75, 2), 0.5)
        self.assertEqual(ramp_duty(1.0, 3.1, 2), 0.0)

    def test_motor_tuple(self):
        self.assertEqual(motor_tuple(2, -0.5), (0, -500, 0, 0))
        self.assertEqual(motor_tuple(4, 3.0), (0, 0, 0, 1000))
        with self.assertRaises(ValueError):
            motor_tuple(5, 0.1)

    def test_stop_time_and_summary(self):
        # 100 counts per 0.05 s until sample 20 (t=1.0), coasting 20/sample to 23, still from 24
        samples, enc = [], 0
        for i in range(40):
            if i <= 20:
                enc += 100
            elif i <= 23:
                enc += 20
            samples.append(Sample(i * 0.05, enc, 1.0 + (0.5 if i == 5 else 0), False))
        st = stop_time(samples, 1.0)
        self.assertAlmostEqual(st, 0.2, places=6)
        s = summarize(samples[:20], cpr=2000)
        self.assertAlmostEqual(s["counts_per_s"], 2000.0, places=6)
        self.assertAlmostEqual(s["rpm"], 60.0, places=6)
        self.assertEqual(s["i_peak"], 1.5)
        self.assertFalse(s["fault"])


if __name__ == "__main__":
    unittest.main()
