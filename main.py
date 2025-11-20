from moveWindow import *
import initVideo
import pygame

frameRetcs = []
with open("gifRects.csv","r") as f:
    text = f.read()
    frames = text.split("---")
    for i in frames:
        print(i.split("\n"))
        i = [tuple([int(z) for z in (x.replace(')','').replace('(','')).split(',') if z != '']) for x in i.split("\n")]
        frameRetcs.append([x for x in i if len(x) > 0])
    frameRetcs.pop()
print(frameRetcs)

window_count = len(frameRetcs[0])
initVideo.init_windows(window_count)

frame_number = 0
while True:
    #time.sleep(0.3)
    frame_number+=1
    if frame_number > len(frameRetcs)-1: frame_number=0
    #for i in range(len())
    for i in range(window_count):
        frame = frameRetcs[frame_number][i]
        #move_external_window("Terminal_1", 500, 1, 1, 1) 
        move_external_window(i, frame[0], frame[1], frame[2], frame[3]) 
    pass