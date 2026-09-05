"""Pure angle-convention controls; no Unreal imports or engine launches."""
import unittest
import journey_pose_math as P


class PoseMath(unittest.TestCase):
    def test_yaw_turns_forward_right_and_preserves_up(self):
        rows=P.axes(P.quaternion([0,90,0]))
        for a,b in zip(rows,([0,1,0],[-1,0,0],[0,0,1])):
            for x,y in zip(a,b): self.assertAlmostEqual(x,y)

    def test_pitch_turns_forward_up(self):
        for x,y in zip(P.axes(P.quaternion([90,0,0]))[0],[0,0,1]): self.assertAlmostEqual(x,y)

    def test_roll_turns_right_down(self):
        for x,y in zip(P.axes(P.quaternion([0,0,90]))[1],[0,0,-1]): self.assertAlmostEqual(x,y)

    def test_actual_positional_bug_is_rejected(self):
        with self.assertRaises(ValueError): P.verify(P.quaternion([90,0,0]),[0,90,0])

    def test_combined_angle_permutation_is_rejected(self):
        with self.assertRaises(ValueError): P.verify(P.quaternion([31,-23,17]),[17,31,-23])

    def test_native_axes_cannot_repeat_wrong_constructor(self):
        with self.assertRaises(ValueError): P.verify(P.quaternion([0,90,0]),[0,90,0],P.axes(P.quaternion([90,0,0])))

    def test_wrapping_and_quaternion_double_cover(self):
        P.verify(P.quaternion([0,450,0]),[0,90,0])
        P.verify([-v for v in P.quaternion([17,31,-23])],[17,31,-23])

    def test_nonunit_nonfinite_and_bool_rejected(self):
        for q,r in (([0,0,0,2],[0,0,0]),([0,0,0,1],[0,float('nan'),0]),([0,0,0,1],[True,0,0])):
            with self.assertRaises(ValueError): P.verify(q,r)


if __name__=="__main__": unittest.main()
