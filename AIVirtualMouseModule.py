import math
import cv2
import numpy as np
import HandTrackingModule as htm
import time
import pydirectinput
import pyautogui

##########################
wCam, hCam = 640, 480
frameR = 10 # Frame Reduction
smoothening = 1
#########################

pTime = 0
plocX, plocY = 0, 0
clocX, clocY = 0, 0

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
detector = htm.handDetector(maxHands=1)
wScr, hScr = pyautogui.size()

#Variable to track the last left-click time
left_click_time = 0
cooldown_duration = 0.5 


# Variable to track the last right-click time
right_click_time = 0


dragging = False
pyautogui.FAILSAFE = False

while True:
    # 1. Find Hand Landmarks
    success, img = cap.read()
    img = detector.findHands(img)
    lmList, bbox = detector.findPosition(img)

    # 2. Get the tip of the index and middle fingers
    if len(lmList) != 0:
        x1, y1 = lmList[8][1:]
        x2, y2 = lmList[12][1:]

        # print(x1, y1, x2, y2)

        # 3. Check which fingers are up
        fingers = detector.fingersUp()
        # print(fingers)

        cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2)

        # 4. Only Index Finger is up: Moving Mode
        if fingers[1] == 1  and sum(fingers) == 1:

            # 5. Convert Coordinates
            x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
            y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))


            # 6. Smoothen Values
            clocX = plocX + (x3 - plocX) / smoothening
            clocY = plocY + (y3 - plocY) / smoothening
            
            
            
            

            # 7. Move Mouse
            cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
            # pyautogui.moveTo(wScr - clocX, clocY)
            pydirectinput.moveTo(int(wScr - clocX), int(clocY), duration=0.1)
            plocX, plocY = clocX, clocY

        # 8. Both Index and Middle Fingers are Up: Left Clicking Mode
        if fingers[1] == 1 and fingers[2] == 1  and sum(fingers) == 2:

            # 9. Find Distance Between Fingers
            length, img, lineInfo = detector.findDistance(8, 12, img)
            # print(f"Length: {length}")

            # 10. Left-Click mouse if distance short
            if length < 30 and (time.time() - left_click_time) > cooldown_duration:
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0,
                                            255, 0), cv2.FILLED)
                pyautogui.click()
                left_click_time = time.time()

        # 9. Both Index and Thumb Fingers are Up: Right Clicking Mode
        if fingers[0] == 1 and fingers[1] == 1  and sum(fingers) == 2:

            # Find Distance Between Fingers
            length, img, lineInfo = detector.findDistance(4, 8, img)
            # print(f"Length: {length}")

            # Right-Click mouse if distance short
            if length < 30 and (time.time() - right_click_time) > cooldown_duration:
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0,
                                            255, 0), cv2.FILLED)
                pyautogui.rightClick()
                right_click_time = time.time()

        # 10. Thumb Finger is Up: take a screenshot
        if fingers[0] == 1 and sum(fingers) == 1:
            screenshot = pyautogui.screenshot()
            screenshot.save(f"screenshot-{int(time.time())}.png")
            cv2.putText(img, "Screenshot Taken", (200, 200), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)
            time.sleep(1)  # Pause to avoid multiple screenshots
        
        
        # 11. If Thumb and pinkie fingers are up, open facebook
        elif fingers[0] == 1 and fingers[4] == 1 and sum(fingers) == 2:
            # press the window key:
            pyautogui.hotkey("win")
            pyautogui.write("ch")
            time.sleep(1)
            # press right arrow
            pyautogui.press("right")
            # press down arrow
            pyautogui.press("down")
            
            pyautogui.press("enter")
            time.sleep(1)
            pyautogui.write("facebook")
            pyautogui.press("enter")

        # 12. Drag and Drop action when all fingers are up
        if all(fingers):  # All fingers are up
            if not dragging:
                pyautogui.mouseDown()
                dragging = True
            # Optional: move mouse position during dragging (if required)
            x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
            y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))
            
            # Smoothen Values
            clocX = plocX + (x3 - plocX) / smoothening
            clocY = plocY + (y3 - plocY) / smoothening

            pydirectinput.moveTo(int(wScr - clocX), int(clocY), duration=0)
        else:
            if dragging:
                pyautogui.mouseUp()  # Release the drag
                dragging = False
        # Update previous location
        plocX, plocY = clocX, clocY

    # 11. Frame Rate
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
    # 12. Display

    cv2.imshow("Image", img)
    cv2.waitKey(1)