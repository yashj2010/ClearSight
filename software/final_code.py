import time
import board
import neopixel_spi as neopixel
from gpiozero import Button, OutputDevice
import threading
import random
import cv2
import mediapipe as mp
import csv

# NeoPixel Config
NUM_PIXELS = 50
PIXEL_ORDER = neopixel.GRB
spi = board.SPI()
pixels = neopixel.NeoPixel_SPI(spi, NUM_PIXELS, pixel_order=PIXEL_ORDER, auto_write=False)
DELAY = 0.2
GREEN = 0x00FF00
RED = 0xFF0000

# Game settings
TOTAL_FLASHES = 8
FLASH_TIME = 60
RED_FLASH_DELAY = 2


# GPIO Setup for Buttons
btn_down = Button(26, pull_up=True)
btn_up = Button(13, pull_up=True)
btn_left = Button(6, pull_up=True)
btn_right = Button(5, pull_up=True)
btn_side = Button(19, pull_up=True)

# Motor GPIO
IN1 = OutputDevice(17)
IN2 = OutputDevice(18)
IN3 = OutputDevice(27)
IN4 = OutputDevice(22)
pins = [IN1, IN2, IN3, IN4]

sequence = [
    [1, 0, 0, 0],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 0, 1],
    [1, 0, 0, 1]
]

# Shared State
brightness = 0.5
current_position = 0
direction = 1
score = 0
motor_enabled = True
motor_angle = 0  # Track motor angle

# Game state
flash_times = []
flash_count = 0
start_time = 0
end_time = 0
last_flash_time = 0
last_move = 0

# Logging
csv_file = open("eye_game_log.csv", mode="w", newline="")
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["timestamp", "motor_angle", "led_position", "led_color", "iris_x", "iris_y", "btn_down", "btn_up"])
start_log = time.time()

def apply_brightness(color, brightness):
    r = int(((color >> 16) & 0xFF) * brightness)
    g = int(((color >> 8) & 0xFF) * brightness)
    b = int((color & 0xFF) * brightness)
    return (r << 16) | (g << 8) | b

def reset_game():
    global current_position, direction, flash_times, flash_count, start_time
    global end_time, last_flash_time, score, brightness, last_move

    print("Game Reset!")
    current_position = 0
    direction = 1
    score = 0
    brightness = 0.5
    start_time = time.time()
    end_time = start_time + FLASH_TIME
    last_flash_time = start_time
    last_move = start_time
    flash_times = sorted([start_time + random.uniform(0, FLASH_TIME) for _ in range(TOTAL_FLASHES)])
    flash_count = 0
    pixels.fill(0)
    pixels.show()

# --- Game Thread ---
def game_thread():
    global current_position, direction, flash_count, last_flash_time, last_move, score, brightness

    reset_game()

    red_flash_active = False
    red_flash_start_time = 0
    red_flash_duration = 1  # seconds
    button_checked = False

    while True:
        current_time = time.time()

        if btn_side.is_pressed:
            reset_game()
            time.sleep(0.5)

        if btn_left.is_pressed:
            brightness = max(0.1, brightness - 0.1)
            print(f"Brightness Decreased: {int(brightness * 100)}%")
            time.sleep(0.2)

        if btn_right.is_pressed:
            brightness = min(1.0, brightness + 0.1)
            print(f"Brightness Increased: {int(brightness * 100)}%")
            time.sleep(0.2)

        time.sleep(0.001)

        # Move LED (only if not in red flash)
        if current_time - last_move >= DELAY and not red_flash_active:
            pixels.fill(0)
            pixels[current_position] = apply_brightness(GREEN, brightness)
            pixels.show()
            current_position += direction
            if current_position <= 0 or current_position >= NUM_PIXELS - 1:
                direction *= -1
            last_move = current_time

        time.sleep(0.001)

        # Start a new red flash if it's time
        if not red_flash_active and flash_count < TOTAL_FLASHES and current_time >= flash_times[flash_count]:
            if current_time - last_flash_time >= RED_FLASH_DELAY:
                red_flash_active = True
                red_flash_start_time = current_time
                button_checked = False
                pixels.fill(0)
                pixels[current_position] = apply_brightness(RED, brightness)
                pixels.show()
                last_flash_time = current_time
                print(f"Red flash {flash_count + 1} started at {current_position}")

        # Handle red flash duration and input
        if red_flash_active:
            # Check for one-time button press
            if not button_checked:
                if btn_down.is_pressed and current_position < 25:
                    score += 1
                    button_checked = True
                    print(f"Correct DOWN press! Score: {score}")
                elif btn_up.is_pressed and current_position >= 25:
                    score += 1
                    button_checked = True
                    print(f"Correct UP press! Score: {score}")

            # End red flash after duration
            if current_time - red_flash_start_time >= red_flash_duration:
                red_flash_active = False
                flash_count += 1
                pixels.fill(0)
                pixels[current_position] = apply_brightness(GREEN, brightness)
                pixels.show()
                print(f"Red flash {flash_count} ended")

        if current_time >= end_time:
            print(f"Game Over! Final Score: {score} / {TOTAL_FLASHES}")
            time.sleep(2)
            reset_game()
            red_flash_active = False

        time.sleep(0.001)


# --- Motor Thread ---
def motor_thread():
    global motor_angle
    direction = 1
    while True:
        if motor_enabled:
            steps = 400
            degrees_per_step = 360 / (len(sequence) * steps)
            seq = sequence if direction == 1 else list(reversed(sequence))
            for _ in range(steps):
                for step in seq:
                    for pin, val in zip(pins, step):
                        pin.value = val
                    motor_angle += degrees_per_step * direction
                    motor_angle %= 360
                    time.sleep(0.0015)
            for pin in pins:
                pin.off()
            direction *= -1
            time.sleep(0.5)
        else:
            time.sleep(0.1)

# --- Camera Thread ---
def camera_thread():
    iris_index = 473
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)

    print("Camera thread started. Press 'q' in window to exit.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)

        iris_x = iris_y = ""
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                iris = face_landmarks.landmark[iris_index]
                iris_x = round(iris.x, 4)
                iris_y = round(iris.y, 4)
                x = int(iris.x * frame.shape[1])
                y = int(iris.y * frame.shape[0])
                cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

        led_color = "red" if pixels[current_position] == apply_brightness(RED, brightness) else "green"

        timestamp = round(time.time() - start_log, 3)
        csv_writer.writerow([
            timestamp,
            round(motor_angle, 2),
            current_position,
            led_color,
            iris_x,
            iris_y,
            btn_down.is_pressed,
            btn_up.is_pressed
        ])

        cv2.imshow("Iris Tracking", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.005)

    cap.release()
    cv2.destroyAllWindows()
    csv_file.close()

# --- Start Threads ---
t1 = threading.Thread(target=game_thread, daemon=True)
t2 = threading.Thread(target=motor_thread, daemon=True)
t3 = threading.Thread(target=camera_thread, daemon=True)
t1.start()
t2.start()
t3.start()

# Keep alive
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    csv_file.close()
    print("CSV file closed. Exiting.")
