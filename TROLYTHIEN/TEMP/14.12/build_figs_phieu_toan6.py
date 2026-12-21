# -*- coding: utf-8 -*-
"""
Vẽ hình minh họa 300 DPI cho Phiếu bài tập Toán 6 (Ôn tập Cuối HK1)
Lưu tại TROLYTHIEN/TEMP/14.12/figs/
"""
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, PathPatch, Wedge
from matplotlib.path import Path

OUT_DIR = r"TROLYTHIEN/TEMP/14.12/figs"
os.makedirs(OUT_DIR, exist_ok=True)


def draw_star5(ax, cx=0, cy=0, R=1.0, r=0.38):
    pts = []
    for i in range(10):
        ang = math.radians(90 + i * 36)
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FDE68A", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_pinwheel(ax, cx=0, cy=0, R=0.95):
    # Chong chóng 4 cánh quay 90 độ (chỉ có tâm đối xứng, không có trục đối xứng)
    for k in range(4):
        ang = math.radians(k * 90)
        ca, sa = math.cos(ang), math.sin(ang)
        # Tam giác cánh: (0,0) -> (R,0) -> (R, R) xoay 90*k
        raw = [(0, 0), (0, R), (-0.65 * R, R)]
        pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in raw]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#93C5FD", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_heart(ax, cx=0, cy=0, scale=0.055):
    t = np.linspace(0, 2 * np.pi, 300)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    pts = np.column_stack([cx + x * scale, cy + y * scale + 0.08])
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FBCFE8", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_flower6(ax, cx=0, cy=0):
    # Bông hoa 6 cánh đều (có cả trục đối xứng và tâm đối xứng)
    for k in range(6):
        ang = math.radians(k * 60 + 30)
        px = cx + 0.56 * math.cos(ang)
        py = cy + 0.56 * math.sin(ang)
        ax.add_patch(Circle((px, py), 0.36, facecolor="#A7F3D0", edgecolor="#1E293B", linewidth=1.6))
    ax.add_patch(Circle((cx, cy), 0.25, facecolor="#F97316", edgecolor="#1E293B", linewidth=1.6, zorder=5))


def build_fig_bai9_doi_xung():
    fig, axes = plt.subplots(1, 4, figsize=(6.2, 1.85), dpi=300)
    titles = ["Hình 1", "Hình 2", "Hình 3", "Hình 4"]
    drawers = [draw_star5, draw_pinwheel, draw_heart, draw_flower6]
    for ax, title, fn in zip(axes, titles, drawers):
        fn(ax)
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.15, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(0, -1.35, title, ha="center", va="top", fontsize=10, fontfamily="Times New Roman", color="#0F172A")
    plt.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.22, wspace=0.12)
    path = os.path.join(OUT_DIR, "bai9_doi_xung.png")
    fig.savefig(path, dpi=300, facecolor="none", transparent=True)
    plt.close(fig)
    return path


def draw_equilateral_tri(ax):
    pts = [(0, 0.92), (-0.92 * math.sin(math.pi/3), -0.46), (0.92 * math.sin(math.pi/3), -0.46)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FDE68A", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_parallelogram(ax):
    pts = [(-0.55, 0.6), (0.95, 0.6), (0.55, -0.6), (-0.95, -0.6)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#93C5FD", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_isosceles_trapezoid(ax):
    pts = [(-0.48, 0.62), (0.48, 0.62), (0.92, -0.62), (-0.92, -0.62)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FBCFE8", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def draw_hexagon(ax):
    pts = [(0.92 * math.cos(math.radians(k * 60)), 0.92 * math.sin(math.radians(k * 60))) for k in range(6)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#A7F3D0", edgecolor="#1E293B", linewidth=1.8, joinstyle="round"))


def build_fig_bai10_doi_xung():
    fig, axes = plt.subplots(1, 4, figsize=(6.2, 1.85), dpi=300)
    titles = ["Hình 1", "Hình 2", "Hình 3", "Hình 4"]
    drawers = [draw_equilateral_tri, draw_parallelogram, draw_isosceles_trapezoid, draw_hexagon]
    for ax, title, fn in zip(axes, titles, drawers):
        fn(ax)
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.15, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(0, -1.35, title, ha="center", va="top", fontsize=10, fontfamily="Times New Roman", color="#0F172A")
    plt.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.22, wspace=0.12)
    path = os.path.join(OUT_DIR, "bai10_doi_xung.png")
    fig.savefig(path, dpi=300, facecolor="none", transparent=True)
    plt.close(fig)
    return path


def build_fig_rect_rhombus(filename, rect_lbls, rhom_lbls, W, H, d1_vert, d2_horiz, fill_rect="#EFF6FF", fill_rhom="#FECACA", edge_rect="#1D4ED8", edge_rhom="#DC2626"):
    """Vẽ hình chữ nhật bên ngoài và hình thoi ở giữa, tỷ lệ giải tích chuẩn 1:1."""
    fig, ax = plt.subplots(figsize=(3.5, 2.2), dpi=300)
    # Hình chữ nhật từ (0,0) đến (W, H)
    # Đỉnh: A(0, H), B(W, H), C(W, 0), D(0, 0)
    rect_pts = [(0, H), (W, H), (W, 0), (0, 0)]
    ax.add_patch(Polygon(rect_pts, closed=True, facecolor=fill_rect, edgecolor=edge_rect, linewidth=1.8))

    cx, cy = W / 2.0, H / 2.0
    # Hình thoi ở giữa: đỉnh trên M(cx, cy + d1/2), phải N(cx + d2/2, cy), dưới P(cx, cy - d1/2), trái Q(cx - d2/2, cy)
    rhom_pts = [
        (cx, cy + d1_vert / 2.0),
        (cx + d2_horiz / 2.0, cy),
        (cx, cy - d1_vert / 2.0),
        (cx - d2_horiz / 2.0, cy),
    ]
    ax.add_patch(Polygon(rhom_pts, closed=True, facecolor=fill_rhom, edgecolor=edge_rhom, linewidth=1.6))

    # Hai đường chéo nét đứt
    ax.plot([cx, cx], [cy - d1_vert / 2.0, cy + d1_vert / 2.0], linestyle="--", color="#7F1D1D", linewidth=1.0)
    ax.plot([cx - d2_horiz / 2.0, cx + d2_horiz / 2.0], [cy, cy], linestyle="--", color="#7F1D1D", linewidth=1.0)

    # Nhãn 4 đỉnh HCN
    pad = max(W, H) * 0.045
    ax.text(-pad, H + pad * 0.4, rect_lbls[0], ha="right", va="bottom", fontsize=9.5, fontweight="bold", fontfamily="Times New Roman")
    ax.text(W + pad, H + pad * 0.4, rect_lbls[1], ha="left", va="bottom", fontsize=9.5, fontweight="bold", fontfamily="Times New Roman")
    ax.text(W + pad, -pad * 0.4, rect_lbls[2], ha="left", va="top", fontsize=9.5, fontweight="bold", fontfamily="Times New Roman")
    ax.text(-pad, -pad * 0.4, rect_lbls[3], ha="right", va="top", fontsize=9.5, fontweight="bold", fontfamily="Times New Roman")

    # Nhãn 4 đỉnh Hình thoi (tự động tránh đè cạnh HCN khi d1_vert sát H)
    if H - d1_vert <= 3.0:
        ax.text(cx - pad * 0.9, cy + d1_vert / 2.0 - pad * 0.15, rhom_lbls[0], ha="right", va="center", fontsize=9, fontweight="bold", fontfamily="Times New Roman")
        ax.text(cx - pad * 0.9, cy - d1_vert / 2.0 + pad * 0.15, rhom_lbls[2], ha="right", va="center", fontsize=9, fontweight="bold", fontfamily="Times New Roman")
    else:
        ax.text(cx, cy + d1_vert / 2.0 + pad * 0.45, rhom_lbls[0], ha="center", va="bottom", fontsize=9, fontweight="bold", fontfamily="Times New Roman")
        ax.text(cx, cy - d1_vert / 2.0 - pad * 0.45, rhom_lbls[2], ha="center", va="top", fontsize=9, fontweight="bold", fontfamily="Times New Roman")
    ax.text(cx + d2_horiz / 2.0 + pad * 0.45, cy, rhom_lbls[1], ha="left", va="center", fontsize=9, fontweight="bold", fontfamily="Times New Roman")
    ax.text(cx - d2_horiz / 2.0 - pad * 0.45, cy, rhom_lbls[3], ha="right", va="center", fontsize=9, fontweight="bold", fontfamily="Times New Roman")

    # Kích thước HCN
    ax.text(cx, H + pad * 0.65, f"{W} m", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1E3A8A", fontfamily="Times New Roman")
    ax.text(W + pad * 0.7, cy, f"{H} m", ha="left", va="center", fontsize=9, fontweight="bold", color="#1E3A8A", fontfamily="Times New Roman")

    # Kích thước đường chéo hình thoi
    ax.text(cx + pad * 0.35, cy + d1_vert * 0.16, f"{d1_vert} m", ha="left", va="center", fontsize=8.5, color="#991B1B", fontfamily="Times New Roman")
    ax.text(cx + d2_horiz * 0.18, cy - pad * 0.65, f"{d2_horiz} m", ha="center", va="top", fontsize=8.5, color="#991B1B", fontfamily="Times New Roman")

    ax.set_xlim(-W * 0.12, W * 1.18)
    ax.set_ylim(-H * 0.16, H * 1.20)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    path = os.path.join(OUT_DIR, filename)
    fig.savefig(path, dpi=300, facecolor="none", transparent=True)
    plt.close(fig)
    return path


if __name__ == "__main__":
    p1 = build_fig_bai9_doi_xung()
    p2 = build_fig_bai10_doi_xung()
    p3 = build_fig_rect_rhombus("bai11_manh_dat.png", ["A", "B", "C", "D"], ["M", "N", "P", "Q"], 24, 14, 12, 8)
    p4 = build_fig_rect_rhombus(
        "bai12_khu_vuon.png", ["E", "F", "G", "H"], ["I", "J", "K", "L"], 30, 16, 10, 14,
        fill_rect="#F0FDF4", fill_rhom="#DBEAFE", edge_rect="#15803D", edge_rhom="#1D4ED8"
    )
    for p in (p1, p2, p3, p4):
        print("OK:", p)
