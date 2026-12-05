from __future__ import annotations

import os
import sys
from pathlib import Path

import psutil
from PyQt6.QtCore import Qt, QTimer, QSettings
from PyQt6.QtGui import QMovie, QIcon, QAction, QActionGroup, QTransform, QPainter, QCursor, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QStyle,
    QHBoxLayout,
    QWidget,
    QSystemTrayIcon,
    QMenu,
    QInputDialog,
    QFileDialog,
    QMessageBox,
)


def looping_movie(path: str, parent=None) -> QMovie:
    movie = QMovie(path, parent=parent)
    # Some GIFs specify a finite loop count. Restart them after their last frame.
    movie.finished.connect(movie.start)
    return movie


class BottomBarOverlay(QWidget):
    def __init__(self, gif_path: str, mode: str) -> None:
        super().__init__()
        self.gif_path = gif_path
        self.mode = mode
        self.movies: list[QMovie] = []
        self._drag_pos = None
        self._build_window()

    def _build_window(self) -> None:
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        # Removed WA_TransparentForMouseEvents to allow dragging

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if self.mode == "total":
            count = 1
        elif self.mode == "physical":
            count = psutil.cpu_count(logical=False) or 1
        else:  # logical
            count = psutil.cpu_count(logical=True) or 1

        screen = QApplication.primaryScreen()
        pix = QPixmap(self.gif_path)
        available_width = screen.availableGeometry().width() if screen else 1920
        width = max(1, min(max(32, pix.width()), available_width // count))
        height = max(1, round(width * pix.height() / max(1, pix.width())))
        for _ in range(count):
            lbl = QLabel()
            lbl.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setFixedSize(width, height)
            lbl.setScaledContents(True)
            mov = looping_movie(self.gif_path, lbl)
            mov.start()
            lbl.setMovie(mov)
            layout.addWidget(lbl)
            self.movies.append(mov)

        if screen is not None:
            geo = screen.availableGeometry()
            h = height
            total_w = width * count
            
            start_x = geo.right() - total_w + 1
            start_y = geo.bottom() - h + 1
            self.setGeometry(start_x, start_y, total_w, h)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._drag_pos = None
        event.accept()

    def update_gif(self, new_gif_path: str) -> None:
        self.gif_path = new_gif_path
        for mov in self.movies:
            mov.stop()
            mov.setFileName(self.gif_path)
            mov.start()

    def set_speeds(self, speeds: list[int]) -> None:
        for i, mov in enumerate(self.movies):
            if i < len(speeds):
                mov.setSpeed(speeds[i])
            else:
                mov.setSpeed(speeds[-1] if speeds else 100)

    def set_paused(self, paused: bool) -> None:
        for mov in self.movies:
            mov.setPaused(paused)


class ReleaseOverlay(QWidget):
    def __init__(self, gif_path: str) -> None:
        super().__init__()
        self.gif_path = gif_path
        self.movie = looping_movie(self.gif_path, self)
        self.movie.frameChanged.connect(self.update)
        self.movie.start()
        self._build_window()

    def _build_window(self) -> None:
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        screen = QApplication.primaryScreen()
        if screen is not None:
            self.setGeometry(screen.availableGeometry())

    def set_speed(self, speed: int) -> None:
        self.movie.setSpeed(speed)

    def paintEvent(self, event) -> None:
        pix = self.movie.currentPixmap()
        if pix.isNull():
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w = self.width()
        h = self.height()
        gw = max(32, pix.width())
        gh = max(32, pix.height())

        # Bottom (0 deg)
        for x in range(gw, w - gw, gw):
            painter.drawPixmap(x, h - gh, gw, gh, pix)

        # Top (180 deg)
        pix_180 = pix.transformed(QTransform().rotate(180), Qt.TransformationMode.SmoothTransformation)
        for x in range(gw, w - gw, gw):
            painter.drawPixmap(x, 0, gw, gh, pix_180)

        # Left (90 deg)
        pix_90 = pix.transformed(QTransform().rotate(90), Qt.TransformationMode.SmoothTransformation)
        for y in range(gw, h - gw, gw):
            painter.drawPixmap(0, y, gh, gw, pix_90)

        # Right (-90 deg)
        pix_m90 = pix.transformed(QTransform().rotate(-90), Qt.TransformationMode.SmoothTransformation)
        for y in range(gw, h - gw, gw):
            painter.drawPixmap(w - gh, y, gh, gw, pix_m90)

        def draw_corner(cx: float, cy: float, angle: float):
            painter.save()
            painter.translate(cx, cy)
            painter.rotate(angle)
            painter.drawPixmap(int(-gw/2), int(-gh/2), gw, gh, pix)
            painter.restore()

        # Bottom-Left
        draw_corner(gw/2, h - gh/2, 45)
        # Bottom-Right
        draw_corner(w - gw/2, h - gh/2, -45)
        # Top-Left
        draw_corner(gw/2, gh/2, 135)
        # Top-Right
        draw_corner(w - gw/2, gh/2, -135)


class CpuGifWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()

        # Load settings
        executable_name = Path(sys.executable).stem if getattr(sys, "frozen", False) else "CpuMonitor"
        self.settings = QSettings("GifCpuMonitor", executable_name)
        self.cpu_mode = self.settings.value("cpu_mode", "total")
        self.gif_path = self.settings.value("gif_path", self._default_gif_path())
        if not os.path.exists(self.gif_path):
            self.gif_path = self._default_gif_path()

        self.sampling_rate_ms = int(self.settings.value("sampling_rate_ms", 1000))
        self.speed_multiplier = float(self.settings.value("speed_multiplier", 1.0))
        
        self.stop_enabled = False
        self.stop_threshold = 5

        self.release_overlay: ReleaseOverlay | None = None
        self.bottom_bar: BottomBarOverlay | None = None
        self.show_bottom_bar = self.settings.value("show_bottom_bar", True, type=bool)

        # Movie for the tray icon
        self.tray_movie = looping_movie(self.gif_path, self)
        self.tray_movie.start()

        # Window appearance (hidden by default, used only as a base)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.hide()

        self.tray = QSystemTrayIcon(self)
        self.extra_trays: list[tuple[QSystemTrayIcon, QMovie]] = []
        self._update_tray_icon()
        self.tray.show()

        self.menu = QMenu()
        self._build_menu()

        # Connect frame changed to update icon
        self.tray_movie.frameChanged.connect(self._on_frame_changed)

        # CPU sampling timer
        self.cpu_timer = QTimer(self)
        self.cpu_timer.timeout.connect(self._update_from_cpu)
        self.cpu_timer.start(self.sampling_rate_ms)

        if self.show_bottom_bar:
            self._create_bottom_bar()

        self._update_from_cpu()

    def _default_gif_path(self) -> str:
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, "animation.gif")
        return str(Path(__file__).parent / "animation.gif")

    def _build_menu(self) -> None:
        self.menu.clear()

        # CPU Mode submenu
        self.cpu_menu = QMenu("CPU Mode", self.menu)
        self.mode_group = QActionGroup(self.menu)
        for mode in ("total", "physical", "logical"):
            a = QAction(mode.capitalize(), self.menu, checkable=True)
            a.setChecked(mode == self.cpu_mode)
            a.triggered.connect(lambda checked, m=mode: self._set_cpu_mode(m))
            self.mode_group.addAction(a)
            self.cpu_menu.addAction(a)
        self.menu.addMenu(self.cpu_menu)

        self.menu.addAction("Select Custom GIF...", self._select_custom_gif)
        self.menu.addAction("Set Speed Multiplier...", self._set_speed_multiplier)
        self.menu.addAction("Set Sampling Rate (ms)...", self._set_sampling_rate)

        stop_action = QAction("Toggle Stop Animation", self, checkable=True)
        stop_action.setChecked(self.stop_enabled)
        stop_action.triggered.connect(self._toggle_stop_enabled)
        self.menu.addAction(stop_action)

        self.menu.addAction("Set Stop Threshold (%)...", self._set_stop_threshold)
        self.menu.addSeparator()

        self.release_action = QAction("解放 (Release)", self, checkable=True)
        self.release_action.toggled.connect(self._toggle_release_mode)
        self.menu.addAction(self.release_action)

        show_bar_action = QAction("Show/Hide Bottom Bar", self, checkable=True)
        show_bar_action.setChecked(self.show_bottom_bar)
        show_bar_action.toggled.connect(self._toggle_bottom_bar)
        self.menu.addAction(show_bar_action)

        self.menu.addAction("Exit", lambda: QApplication.quit())

        self.tray.setContextMenu(self.menu)
        self._sync_tray_count()

    def _sync_tray_count(self) -> None:
        count = 1 if self.cpu_mode == "total" else (psutil.cpu_count(logical=self.cpu_mode == "logical") or 1)
        while len(self.extra_trays) > count - 1:
            tray, movie = self.extra_trays.pop()
            tray.hide()
            movie.stop()
            tray.deleteLater()
            movie.deleteLater()
        while len(self.extra_trays) < count - 1:
            tray = QSystemTrayIcon(self)
            tray.setContextMenu(self.menu)
            movie = looping_movie(self.gif_path, tray)
            movie.frameChanged.connect(lambda _, t=tray, m=movie: self._set_movie_icon(t, m))
            self.extra_trays.append((tray, movie))
            movie.start()
            self._set_movie_icon(tray, movie)
            tray.show()

    def _set_cpu_mode(self, mode: str) -> None:
        self.cpu_mode = mode
        self.settings.setValue("cpu_mode", mode)
        self._sync_tray_count()
        if self.bottom_bar is not None:
            self.bottom_bar.close()
            self.bottom_bar.deleteLater()
            self.bottom_bar = None
            self._create_bottom_bar()

    def _select_custom_gif(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            None, "Select GIF", "", "GIF Files (*.gif);;All Files (*)"
        )
        if file_path:
            self._set_gif(file_path)

    def _set_gif(self, file_path: str) -> None:
        if file_path:
            self.gif_path = file_path
            self.settings.setValue("gif_path", self.gif_path)
            
            self.tray_movie.stop()
            self.tray_movie.setFileName(self.gif_path)
            self.tray_movie.start()
            for tray, movie in self.extra_trays:
                movie.stop()
                movie.setFileName(self.gif_path)
                movie.start()

            if self.bottom_bar is not None:
                self.bottom_bar.close()
                self.bottom_bar.deleteLater()
                self._create_bottom_bar()

            if self.release_overlay is not None:
                was_visible = self.release_overlay.isVisible()
                self.release_overlay.close()
                self.release_overlay.deleteLater()
                self.release_overlay = ReleaseOverlay(self.gif_path)
                if was_visible:
                    self.release_overlay.show()

    def _set_speed_multiplier(self) -> None:
        val, ok = QInputDialog.getDouble(self, "Speed Multiplier", "Multiplier:", self.speed_multiplier, 0.1, 5.0, 2)
        if ok:
            self.speed_multiplier = val
            self.settings.setValue("speed_multiplier", val)

    def _set_sampling_rate(self) -> None:
        val, ok = QInputDialog.getInt(self, "Sampling Rate", "Milliseconds:", self.sampling_rate_ms, 100, 10000, 100)
        if ok:
            self.sampling_rate_ms = val
            self.settings.setValue("sampling_rate_ms", val)
            self.cpu_timer.start(self.sampling_rate_ms)

    def _toggle_stop_enabled(self, checked: bool) -> None:
        self.stop_enabled = checked

    def _set_stop_threshold(self) -> None:
        val, ok = QInputDialog.getInt(self, "Stop Threshold", "Percent threshold:", self.stop_threshold, 0, 100)
        if ok:
            self.stop_threshold = val

    def _create_bottom_bar(self) -> None:
        self.bottom_bar = BottomBarOverlay(self.gif_path, self.cpu_mode)
        self.bottom_bar.show()

    def _toggle_bottom_bar(self, checked: bool) -> None:
        self.show_bottom_bar = checked
        self.settings.setValue("show_bottom_bar", checked)
        if checked:
            if self.bottom_bar is None:
                self._create_bottom_bar()
            else:
                self.bottom_bar.show()
        else:
            if self.bottom_bar is not None:
                self.bottom_bar.hide()
                self.bottom_bar.deleteLater()
                self.bottom_bar = None

    def _toggle_release_mode(self, checked: bool) -> None:
        if checked:
            if self.release_overlay is None:
                self.release_overlay = ReleaseOverlay(self.gif_path)
            self.release_overlay.show()
            self.release_overlay.raise_()
        elif self.release_overlay is not None:
            self.release_overlay.hide()

    def _on_frame_changed(self, frame_no: int) -> None:
        self._update_tray_icon()

    def _update_tray_icon(self) -> None:
        self._set_movie_icon(self.tray, self.tray_movie)

    def _set_movie_icon(self, tray: QSystemTrayIcon, movie: QMovie) -> None:
        pix = movie.currentPixmap()
        if not pix.isNull():
            scaled = pix.scaled(
                64,
                64,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            tray.setIcon(QIcon(scaled))
            return

        fallback = self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        tray.setIcon(fallback)

    def _calculate_speed(self, cpu_val: float) -> int:
        response = (cpu_val / 100.0) ** 0.65
        speed = int((35 + 265 * response) * self.speed_multiplier)
        return max(1, min(speed, 1000))

    def _update_from_cpu(self) -> None:
        total_cpu = psutil.cpu_percent(interval=None)
        
        # Determine speeds for bottom bar
        if self.cpu_mode == "total":
            cpu_vals = [total_cpu]
        elif self.cpu_mode == "logical":
            cpu_vals = list(psutil.cpu_percent(interval=None, percpu=True))
        else:  # physical
            logical = psutil.cpu_percent(interval=None, percpu=True)
            physical_count = psutil.cpu_count(logical=False) or 1
            groups = max(1, len(logical) // physical_count)
            cpu_vals = []
            for p in range(physical_count):
                start = p * groups
                group = logical[start : start + groups]
                if group:
                    cpu_vals.append(sum(group) / len(group))
                else:
                    cpu_vals.append(0.0)

        # Update Tray Icon
        first_cpu = cpu_vals[0] if cpu_vals else total_cpu
        self.tray.setToolTip(f"CPU: {first_cpu:.1f}%")
        tray_speed = self._calculate_speed(total_cpu)
        self.tray_movie.setSpeed(self._calculate_speed(first_cpu))
        if self.stop_enabled and first_cpu < self.stop_threshold:
            self.tray_movie.setPaused(True)
        else:
            self.tray_movie.setPaused(False)
        for i, (tray, movie) in enumerate(self.extra_trays, start=1):
            value = cpu_vals[i] if i < len(cpu_vals) else 0.0
            tray.setToolTip(f"CPU {i + 1}: {value:.1f}%")
            movie.setSpeed(self._calculate_speed(value))
            movie.setPaused(self.stop_enabled and value < self.stop_threshold)

        # Update Release Overlay (always Total CPU speed)
        if self.release_overlay is not None and self.release_overlay.isVisible():
            self.release_overlay.set_speed(tray_speed)

        # Update Bottom Bar (each core's speed)
        if self.bottom_bar is not None and self.bottom_bar.isVisible():
            speeds = [self._calculate_speed(val) for val in cpu_vals]
            self.bottom_bar.set_speeds(speeds)
            
            # Pause bottom bar movies if stop enabled and that core is below threshold
            if self.stop_enabled:
                for i, mov in enumerate(self.bottom_bar.movies):
                    val = cpu_vals[i] if i < len(cpu_vals) else 0.0
                    mov.setPaused(val < self.stop_threshold)
            else:
                self.bottom_bar.set_paused(False)

def main() -> int:
    psutil.cpu_percent(interval=None) # initialization
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    widget = CpuGifWidget()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
