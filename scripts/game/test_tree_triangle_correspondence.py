"""Counterexamples for correspondence that individual sorted corners cannot prove."""
import unittest
import numpy as np
from tree_triangle_correspondence import match_triangles


def triangle(z=0, normal=1):
    return np.array([[0, 0, z, 0, 0, 0, 0, normal],
                     [1, 0, z, 1, 0, 0, 0, normal],
                     [0, 1, z, 0, 1, 0, 0, normal]], dtype=float)


class TriangleCorrespondenceTests(unittest.TestCase):
    def test_coincident_opposite_faces_reordered(self):
        front = triangle()
        back = triangle(normal=-1)[[0, 2, 1]]
        source = np.stack([front, back])
        native = np.stack([back[[1, 2, 0]], front[[2, 0, 1]]])
        result = match_triangles(source, native)
        self.assertEqual(result['result'], 'ORIENTED_TRIANGLE_BIJECTION_PASS')
        self.assertEqual(result['winding'], 'preserved')

    def test_actual_normal_flip_fails(self):
        source = np.stack([triangle(), triangle(2)])
        native = source.copy()
        native[1, :, 5:] *= -1
        self.assertEqual(match_triangles(source, native)['result'], 'ORIENTED_TRIANGLE_BIJECTION_FAIL')

    def test_duplicate_multiplicity_is_required(self):
        a, b = triangle(), triangle(2)
        # Every source triangle has a candidate, but the counts do not match.
        source = np.stack([a, a, b])
        native = np.stack([a, b, b])
        self.assertEqual(match_triangles(source, native)['result'], 'ORIENTED_TRIANGLE_BIJECTION_FAIL')

    def test_one_reversed_face_fails(self):
        source = np.stack([triangle(), triangle(2)])
        native = source.copy()
        native[1] = native[1, [0, 2, 1]]
        self.assertEqual(match_triangles(source, native)['result'], 'ORIENTED_TRIANGLE_BIJECTION_FAIL')

    def test_uv_corner_defect_fails(self):
        source = triangle()
        native = source.copy()
        native[0, 3] += .001
        self.assertEqual(match_triangles(source, native)['result'], 'ORIENTED_TRIANGLE_BIJECTION_FAIL')


if __name__ == '__main__':
    unittest.main()
