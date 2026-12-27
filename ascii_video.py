"""Play a video as ASCII art.
Usage: python ascii_video.py video.mp4 [--cols 160]
Needs: pip install opencv-python numpy pygame
"""
import argparse
import sys

import cv2
import numpy as np
import pygame

ASCII_CHARS = " .:-=+*#%@"          # dark -> bright
FG, BG = (235, 225, 205), (0, 0, 0)


def load_frames(path, cols, cell_w, cell_h):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    raw, size = [], None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if size is None:
            h, w = gray.shape
            # character cells are taller than wide, so use fewer rows
            size = (cols, max(1, int(h / w * cols * cell_w / cell_h)))
        raw.append(cv2.resize(gray, size, interpolation=cv2.INTER_AREA))
    cap.release()
    if not raw:
        sys.exit(f"Error: no frames read from {path!r}")

    # one contrast range for the whole video prevents flicker
    lo, hi = np.percentile(np.stack(raw), (5, 95))
    hi = max(hi, lo + 1)
    top = len(ASCII_CHARS) - 1
    frames = [(np.clip((f - lo) / (hi - lo), 0, 1) * top).astype(np.uint8)
              for f in raw]
    return frames, size, fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--cols", type=int, default=160, help="characters per row")
    args = ap.parse_args()

    pygame.init()
    font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", 10, bold=True)
    cell_w, cell_h = font.size("M")

    print("Loading and processing frames...")
    frames, (cols, rows), fps = load_frames(args.video, args.cols, cell_w, cell_h)

    full = pygame.Surface((cols * cell_w, rows * cell_h))
    screen_h = pygame.display.Info().current_h
    scale = min(1.0, screen_h * 0.9 / full.get_height())
    screen = pygame.display.set_mode(
        (int(full.get_width() * scale), int(full.get_height() * scale)))
    pygame.display.set_caption("ASCII video (Esc to quit)")

    # draw each character once, then just copy it: much faster
    glyphs = [font.render(c, True, FG, BG) for c in ASCII_CHARS]
    clock = pygame.time.Clock()
    i = 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
        full.blits([(glyphs[v], (x * cell_w, y * cell_h))
                    for y, row in enumerate(frames[i].tolist())
                    for x, v in enumerate(row)], doreturn=False)
        pygame.transform.smoothscale(full, screen.get_size(), screen)
        pygame.display.flip()
        clock.tick(fps)
        i = (i + 1) % len(frames)


if __name__ == "__main__":
    main()
