import time

def delay(seconds):
    time.sleep(seconds)

def quivers(ax, matrix, label="", length=0.5):
    origin = matrix[:3, 3]
    x_axis = matrix[:3, 0] * length
    y_axis = matrix[:3, 1] * length
    z_axis = matrix[:3, 2] * length

    ax.quiver(*origin, *x_axis, color='r', arrow_length_ratio=0.1)
    ax.quiver(*origin, *y_axis, color='g', arrow_length_ratio=0.1)
    ax.quiver(*origin, *z_axis, color='b', arrow_length_ratio=0.1)

    if label:
        ax.text(*origin, label, fontsize=8)