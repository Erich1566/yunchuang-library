import cv2
import numpy as np


def detect(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    mask = ink.copy()
    for shape in [(140, 1), (1, 140)]:
        line = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones(shape, np.uint8))
        mask = cv2.subtract(mask, line)
    boxes = []
    for size in (7, 5, 9):
        dilated = cv2.dilate(mask, np.ones((size, size), np.uint8))
        for x, y, w, h, area in cv2.connectedComponentsWithStats(dilated)[2][1:].tolist():
            if not (64 <= w <= 110 and 60 <= h <= 123 and area > 1200):
                continue
            if any(abs(x-a)<32 and abs(y-b)<32 for a,b,_,_ in boxes):
                continue
            boxes.append((x,y,w,h))
    for x,y,w,h in sorted(boxes, key=lambda b: (-b[0], b[1])):
        # A double-width head occupies both annotation lanes, with small
        # print immediately to its right or following it down the column.
        right = ink[y:y+h,x+w:x+w+75]
        below = ink[y+h:y+h+85,x:x+w]
        def paired(zone):
            return all(z.size and (z>0).mean() > .06 for z in np.array_split(zone,2,axis=1))
        crop = ink[y:y+h,x:x+w]
        # Broken rings still have ink at nearly every polar angle.
        theta = np.arange(120)*np.pi/60
        radii = np.arange(.413,.493,.01)[:,None]
        u = (w*(.5+radii*np.cos(theta))).astype(int)
        v = (h*(.5+radii*np.sin(theta))).astype(int)
        circle = (crop[v,u]>0).any(axis=0).mean() >= .84
        if circle:
            tag = 'circle'
        elif w < 68 or h > 101 or not .75 <= w/h <= 1.38:
            tag = 'size'
        elif not (paired(right) or paired(below)) or any(
                np.count_nonzero(crop[:,i])<2 for i in range(w//2-6,w//2+7)):
            tag = 'layout'
        else:
            tag = 'pass'
        yield [x,y,w,h], tag
