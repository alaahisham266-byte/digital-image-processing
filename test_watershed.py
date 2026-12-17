import cv2
import numpy as np
from watershed_processing import apply_watershed
from watershed_processing import mark_boundaries
from watershed_processing import color_objects
from watershed_processing import extract_objects
from watershed_processing import extract_objects
from watershed_processing import count_objects





image = cv2.imread("results/member5/closing.ppm",
                   cv2.IMREAD_GRAYSCALE )

result = apply_watershed(image)

boundary_image = mark_boundaries(image,result)
cv2.imwrite("results/member7/water_boundaries.png",
             boundary_image)

colored_image = color_objects(result)
cv2.imwrite("results/member7/water_colored.png",
             colored_image)

objects = extract_objects(image, result)
print("Number of extracted objects is :", len(objects))

for i, obj in enumerate(objects):
    cv2.imwrite(f"results/member7/object_{i+1}.png",
             obj)

total_objects = count_objects(objects) 
print("Total object",total_objects)  
