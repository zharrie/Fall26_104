# Shape has area() returning 0. Create Rectangle(w, h) and
#       Circle(r) that OVERRIDE area(). Loop over a list of shapes and
#       print each area (rounded to 2 decimals).
import math


class Shape:
    def area(self):
        return 0.0
    
class Rectangle(Shape):
    def __init__(self, w, h):
        self.w = w
        self.h = h

    def area(self):
        return self.w * self.h

class Circle(Shape):
    def __init__(self, r):
        self.r = r

    def area(self):
        return math.pi * (self.r ** 2)


shapes = [Rectangle(5,4), Circle(3.5), Rectangle(2.3, 7), Shape()]

for shape in shapes:
    print(f"{shape.__class__.__name__} Area: {shape.area():.2f}")

    