
import cv2
import mediapipe as mp
import pyautogui
import ctypes
import math
import threading
import time
from collections import deque


class VirtualMouseEngine:

    def __init__(self):
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.005

        self.screen_w, self.screen_h = pyautogui.size()

        self.smoothing = 5

        self.scroll_sensitivity = 1800
        self.scroll_deadzone = 0.002
        self.scroll_smoothing = 0.65

        self.stop_event = threading.Event()
        self.thread = None

        self.frame = None
        self.status = "SYSTEM OFFLINE"

        self.left_clicks = 0
        self.right_clicks = 0

        self.lock = threading.Lock()

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()
        self.frame = None
        self.status = "STARTING CAMERA"

        self.thread = threading.Thread(
            target=self.camera_loop,
            daemon=True
        )
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self.status = "STOPPING"

    def distance(self, p1, p2):
        return math.hypot(
            p1.x - p2.x,
            p1.y - p2.y
        )

    def finger_is_up(self, tip, pip):
        return tip.y < pip.y

    def camera_loop(self):

        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils

        cap = None
        hands = None

        try:
            hands = mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                model_complexity=0,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.6
            )

            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(0)

            if not cap.isOpened():
                self.status = "CAMERA NOT AVAILABLE"
                return

            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            prev_x, prev_y = 0, 0

            left_clicked = False
            right_clicked = False

            scroll_history = deque(maxlen=5)
            scroll_velocity = 0

            # Open hand / fist gesture tracking
            active_hand_gesture = None
            candidate_gesture = None
            candidate_frames = 0

            last_desktop_toggle = 0

            while not self.stop_event.is_set():

                success, frame = cap.read()

                if not success:
                    self.status = "CAMERA ERROR"
                    break

                frame = cv2.flip(frame, 1)

                h, w, _ = frame.shape

                rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                results = hands.process(rgb)

                status = "MOVE MOUSE"

                if results.multi_hand_landmarks:

                    hand = results.multi_hand_landmarks[0]

                    mp_draw.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                    lm = hand.landmark

                    thumb = lm[4]
                    index = lm[8]
                    middle = lm[12]
                    ring = lm[16]
                    pinky = lm[20]

                    index_up = self.finger_is_up(index, lm[6])
                    middle_up = self.finger_is_up(middle, lm[10])
                    ring_up = self.finger_is_up(ring, lm[14])
                    pinky_up = self.finger_is_up(pinky, lm[18])

                    # Detect open palm and fist
                    if (
                        index_up
                        and middle_up
                        and ring_up
                        and pinky_up
                    ):
                        detected_gesture = "OPEN HAND"

                    elif (
                        not index_up
                        and not middle_up
                        and not ring_up
                        and not pinky_up
                    ):
                        detected_gesture = "FIST"

                    else:
                        detected_gesture = None

                    # Confirm gesture for 5 frames
                    if detected_gesture is not None:

                        if detected_gesture == candidate_gesture:
                            candidate_frames += 1
                        else:
                            candidate_gesture = detected_gesture
                            candidate_frames = 1

                    else:
                        candidate_gesture = None
                        candidate_frames = 0

                    special_gesture = (
                        detected_gesture is not None
                    )

                    if (
                        special_gesture
                        and candidate_frames >= 5
                        and candidate_gesture != active_hand_gesture
                    ):

                        if active_hand_gesture is not None:

                            now = time.monotonic()

                            if now - last_desktop_toggle > 0.7:

                                # Send Win + D directly to Windows.
                                # This is more reliable than pyautogui.hotkey()
                                # on this system.
                                user32 = ctypes.windll.user32
                                key_up = 0x0002
                                vk_lwin = 0x5B
                                vk_d = 0x44

                                user32.keybd_event(vk_lwin, 0, 0, 0)
                                user32.keybd_event(vk_d, 0, 0, 0)
                                time.sleep(0.08)
                                user32.keybd_event(vk_d, 0, key_up, 0)
                                user32.keybd_event(vk_lwin, 0, key_up, 0)

                                last_desktop_toggle = now

                        active_hand_gesture = candidate_gesture

                    # DESKTOP TOGGLE MODE
                    if special_gesture:

                        scroll_history.clear()
                        scroll_velocity = 0

                        left_clicked = False
                        right_clicked = False

                        if candidate_frames >= 5:
                            status = (
                                "OPEN HAND"
                                if candidate_gesture == "OPEN HAND"
                                else "FIST"
                            )
                        else:
                            status = "GESTURE DETECTING"

                    else:

                        # TWO FINGER SCROLL
                        scroll_mode = (
                            index_up
                            and middle_up
                            and not ring_up
                            and not pinky_up
                            and self.distance(thumb, index) > 0.06
                        )

                        if scroll_mode:

                            status = "SCROLL MODE"

                            current_y = (
                                index.y + middle.y
                            ) / 2

                            scroll_history.append(current_y)

                            if len(scroll_history) >= 3:

                                movement = (
                                    scroll_history[0]
                                    - scroll_history[-1]
                                )

                                if abs(movement) > self.scroll_deadzone:

                                    target_velocity = (
                                        movement * self.scroll_sensitivity
                                    )

                                    scroll_velocity = (
                                        self.scroll_smoothing * target_velocity
                                        + (1 - self.scroll_smoothing) * scroll_velocity
                                    )

                                    scroll_amount = int(scroll_velocity)

                                    if scroll_amount != 0:

                                        pyautogui.scroll(scroll_amount)

                                        status = (
                                            "SCROLL UP"
                                            if scroll_amount > 0
                                            else "SCROLL DOWN"
                                        )

                            left_clicked = False
                            right_clicked = False

                        else:

                            scroll_history.clear()
                            scroll_velocity = 0

                            # MOUSE MOVEMENT
                            x = int(index.x * w)
                            y = int(index.y * h)

                            cv2.circle(
                                frame,
                                (x, y),
                                10,
                                (255, 0, 255),
                                cv2.FILLED
                            )

                            screen_x = (
                                (x - w * 0.1) / (w * 0.8)
                            ) * self.screen_w

                            screen_y = (
                                (y - h * 0.1) / (h * 0.8)
                            ) * self.screen_h

                            screen_x = max(
                                0, min(self.screen_w - 1, screen_x)
                            )

                            screen_y = max(
                                0, min(self.screen_h - 1, screen_y)
                            )

                            curr_x = prev_x + (
                                screen_x - prev_x
                            ) / self.smoothing

                            curr_y = prev_y + (
                                screen_y - prev_y
                            ) / self.smoothing

                            pyautogui.moveTo(
                                int(curr_x),
                                int(curr_y)
                            )

                            prev_x, prev_y = curr_x, curr_y

                            # LEFT CLICK
                            left_pinch = (
                                self.distance(thumb, index) < 0.045
                            )

                            # RIGHT CLICK
                            right_pinch = (
                                self.distance(thumb, middle) < 0.045
                            )

                            if left_pinch and not left_clicked:

                                pyautogui.click(button="left")

                                left_clicked = True
                                self.left_clicks += 1
                                status = "LEFT CLICK"

                            elif not left_pinch:
                                left_clicked = False

                            if (
                                right_pinch
                                and not right_clicked
                                and not left_pinch
                            ):

                                pyautogui.click(button="right")

                                right_clicked = True
                                self.right_clicks += 1
                                status = "RIGHT CLICK"

                            elif not right_pinch:
                                right_clicked = False

                else:

                    scroll_history.clear()
                    scroll_velocity = 0

                    left_clicked = False
                    right_clicked = False

                    candidate_gesture = None
                    candidate_frames = 0

                    status = "HAND NOT DETECTED"

                cv2.putText(
                    frame,
                    status,
                    (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                with self.lock:
                    self.frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                self.status = status

        except Exception as error:
            self.status = f"ERROR: {error}"
            print("Camera error:", error)

        finally:

            if cap is not None:
                cap.release()

            if hands is not None:
                hands.close()

            with self.lock:
                self.frame = None

            if self.stop_event.is_set():
                self.status = "SYSTEM OFFLINE"

    def get_frame(self):
        with self.lock:
            return self.frame
