class Mode2D:
    def __init__(self, ui):
        self.ui = ui

    @property
    def size(self):
        return 55 * self.ui.grid.columns

    @property
    def limit(self):
        return max(0, len(self.ui.doc.words) - self.size)

    def draw_canvas(self):
        ui = self.ui
        start = ui.current_frame = max(0, min(ui.current_frame, self.limit))
        data = ui.doc.words[start : start + self.size]
        ui.ax.clear()
        ui.ax.plot(
            data, color="white", linewidth=0.7, marker="." if len(data) == 1 else None
        )
        label = "Value: —"
        if ui.selection:
            first, stop = ui.selection
            label = f"Value: {ui.doc.words[first]:05d}"
            if stop == first + 1:
                ui.ax.axvline(first - start, color="#bd090e")
            else:
                ui.ax.axvspan(
                    first - start - 0.5, stop - start - 0.5, color="#888", alpha=0.4
                )
        ui.text_value.configure(text=label)
        ui.ax.set_xlim(-0.5, max(0.5, len(data) - 0.5))
        ui.ax.set_ylim(0, 65535)
        ui.ax.axis("off")
        ui.canvas.draw_idle()
        entry = ui.percentage_entry
        entry.delete(0, "end")
        entry.insert(0, str(round(100 * start / self.limit) if self.limit else 0))

    def on_canvas_click(self, event):
        if event.xdata is None:
            return
        index = self.ui.current_frame + round(event.xdata)
        if 0 <= index < len(self.ui.doc.words):
            self.ui.select((index, index + 1))

    def move(self, step):
        self.ui.current_frame += step
        self.draw_canvas()

    def percentage(self, delta=0):
        try:
            percent = int(self.ui.percentage_entry.get()) + delta
        except ValueError:
            return
        self.ui.current_frame = round(self.limit * max(0, min(percent, 100)) / 100)
        self.draw_canvas()

    def text_to_2d(self):
        if self.ui.selection:
            self.ui.current_frame = self.ui.selection[0]
            self.draw_canvas()
            self.ui.notebook.select(1)
