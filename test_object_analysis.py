import unittest
import numpy as np
from object_analysis import analyze_objects


class TestObjectAnalysis(unittest.TestCase):

    def test_detect_two_objects(self):
        """The function should detect two regions with area >= 50."""
        watershed_result = np.ones((20, 20), dtype=int)
        watershed_result[2:7, 2:12] = 2       # 5 x 10 = 50 pixels
        watershed_result[10:16, 10:20] = 3    # 6 x 10 = 60 pixels

        objects = analyze_objects(watershed_result)

        self.assertEqual(len(objects), 2)
        self.assertEqual([obj["id"] for obj in objects], [2, 3])

    def test_object_measurements(self):
        """The bounding box and area should be calculated correctly."""
        watershed_result = np.ones((15, 20), dtype=int)
        watershed_result[3:8, 4:14] = 2  # height 5, width 10, area 50

        objects = analyze_objects(watershed_result)

        self.assertEqual(len(objects), 1)
        self.assertEqual(
            objects[0],
            {"id": 2, "x": 4, "y": 3, "width": 10, "height": 5, "area": 50}
        )

    def test_ignore_background_and_boundaries(self):
        """Label 1 (background) and -1 (watershed boundaries) are not objects."""
        watershed_result = np.ones((12, 12), dtype=int)
        watershed_result[0, :] = -1

        objects = analyze_objects(watershed_result)

        self.assertEqual(objects, [])

    def test_ignore_regions_smaller_than_50_pixels(self):
        """Regions with area below the project's 50-pixel threshold are ignored."""
        watershed_result = np.ones((12, 12), dtype=int)
        watershed_result[2:7, 2:7] = 2  # 25 pixels

        objects = analyze_objects(watershed_result)

        self.assertEqual(objects, [])

    def test_empty_object_result(self):
        """A label matrix containing only background should return an empty list."""
        watershed_result = np.ones((10, 10), dtype=int)

        objects = analyze_objects(watershed_result)

        self.assertEqual(objects, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
