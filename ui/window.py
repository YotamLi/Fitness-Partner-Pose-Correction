from __future__ import annotations

from pathlib import Path
from typing import Optional

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from algorithm.PoseModule import JOINT_PRESETS, JointPreset
from algorithm.session_stats import SessionStats
from thread.camera import MyCameraThread
from thread.check import MyCheckThread
from thread.vedio import MyVedioThread

ROOT = Path(__file__).resolve().parents[1]


class VideoPanel(QFrame):
    def __init__(self, title: str, subtitle: str):
        super().__init__()
        self.setObjectName("VideoCard")
        self._pixmap = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(6)

        header = QHBoxLayout()
        header.setSpacing(8)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)

        self.title = QLabel(title)
        self.title.setObjectName("PanelTitle")

        self.subtitle = QLabel(subtitle)
        self.subtitle.setObjectName("PanelSubtitle")

        title_box.addWidget(self.title)
        title_box.addWidget(self.subtitle)

        self.badge = QLabel("Standby")
        self.badge.setObjectName("Badge")
        self.badge.setAlignment(Qt.AlignCenter)
        self.badge.setFixedSize(72, 22)

        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.badge)

        self.video = QLabel("Waiting for feed")
        self.video.setObjectName("VideoLabel")
        self.video.setAlignment(Qt.AlignCenter)
        self.video.setMinimumSize(520, 420)
        self.video.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.video.setScaledContents(False)

        layout.addLayout(header)
        layout.addWidget(self.video, 1)

    def set_image(self, qimage):
        self._pixmap = QPixmap.fromImage(qimage)
        self._refresh_pixmap()

        self.badge.setText("Live")
        self.badge.setProperty("state", "live")
        self.badge.style().unpolish(self.badge)
        self.badge.style().polish(self.badge)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh_pixmap()

    def _refresh_pixmap(self):
        if self._pixmap is None:
            return

        scaled = self._pixmap.scaled(
            self.video.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.video.setPixmap(scaled)


class SmallMetric(QFrame):
    def __init__(self, label: str, value: str = "--"):
        super().__init__()
        self.setObjectName("SmallMetric")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(1)

        self.label = QLabel(label)
        self.label.setObjectName("MetricLabel")

        self.value = QLabel(value)
        self.value.setObjectName("MetricValue")

        layout.addWidget(self.label)
        layout.addWidget(self.value)

    def set_value(self, value: str):
        self.value.setText(value)


class MyMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Fitness Partner")
        self.resize(1560, 930)
        self.setMinimumSize(1280, 760)

        self.current_preset: JointPreset = JOINT_PRESETS["left_knee"]
        self.stats = SessionStats()

        self.thread_vedio: Optional[MyVedioThread] = None
        self.thread_camera: Optional[MyCameraThread] = None
        self.thread_check: Optional[MyCheckThread] = None

        self._build_ui()
        self._apply_style()

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("Root")

        root = QVBoxLayout(central)
        root.setContentsMargins(12, 10, 12, 8)
        root.setSpacing(8)

        root.addWidget(self._build_top_bar(), 0)

        video_area = QHBoxLayout()
        video_area.setSpacing(10)

        self.reference_panel = VideoPanel("Reference", "Reference video")
        self.camera_panel = VideoPanel("Camera", "Live camera")

        video_area.addWidget(self.reference_panel, 1)
        video_area.addWidget(self.camera_panel, 1)

        root.addLayout(video_area, 1)
        root.addWidget(self._build_bottom_bar(), 0)

        self.setCentralWidget(central)

        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready.")

    def _build_top_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("TopBar")
        bar.setFixedHeight(76)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(8)

        brand = QLabel("FP")
        brand.setObjectName("BrandMark")
        brand.setAlignment(Qt.AlignCenter)
        brand.setFixedSize(42, 42)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)

        title = QLabel("Fitness Partner")
        title.setObjectName("AppTitle")

        subtitle = QLabel("Pose tracking · Angle scoring")
        subtitle.setObjectName("SubTitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        title_container = QWidget()
        title_container.setObjectName("TitleContainer")
        title_container.setLayout(title_box)
        title_container.setFixedWidth(240)

        joint_group = QFrame()
        joint_group.setObjectName("JointGroup")
        joint_group.setFixedHeight(46)
        joint_group.setFixedWidth(310)

        joint_layout = QHBoxLayout(joint_group)
        joint_layout.setContentsMargins(12, 0, 10, 0)
        joint_layout.setSpacing(8)

        joint_label = QLabel("Joint")
        joint_label.setObjectName("FieldLabel")

        self.joint_combo = QComboBox()
        self.joint_combo.setObjectName("JointCombo")
        self.joint_combo.setFixedWidth(210)

        for key, preset in JOINT_PRESETS.items():
            self.joint_combo.addItem(f"{preset.name}  {preset.points}", key)

        self.joint_combo.setCurrentText(f"{self.current_preset.name}  {self.current_preset.points}")
        self.joint_combo.currentIndexChanged.connect(self.change_joint)

        arrow_label = QLabel("▾")
        arrow_label.setObjectName("ComboArrow")
        arrow_label.setAlignment(Qt.AlignCenter)
        arrow_label.setFixedWidth(16)

        joint_layout.addWidget(joint_label)
        joint_layout.addWidget(self.joint_combo, 1)
        joint_layout.addWidget(arrow_label)

        self.btn_open_video = QPushButton("Load Ref")
        self.btn_open_video.clicked.connect(self.openfile)

        self.btn_camera = QPushButton("Open Cam")
        self.btn_camera.clicked.connect(self.opencamera)

        self.btn_start = QPushButton("Analyze")
        self.btn_start.setObjectName("PrimaryButton")
        self.btn_start.clicked.connect(self.begin_to_check)

        self.btn_pause_video = QPushButton("Pause Ref")
        self.btn_pause_video.clicked.connect(self.toggle_video)

        self.btn_pause_camera = QPushButton("Pause Cam")
        self.btn_pause_camera.clicked.connect(self.toggle_camera)

        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_stats)

        self.btn_exit = QPushButton("Exit")
        self.btn_exit.clicked.connect(self.close)

        compact_buttons = [
            self.btn_open_video,
            self.btn_camera,
            self.btn_start,
            self.btn_pause_video,
            self.btn_pause_camera,
        ]

        small_buttons = [
            self.btn_reset,
            self.btn_exit,
        ]

        for btn in compact_buttons:
            btn.setFixedHeight(42)
            btn.setMinimumWidth(86)

        for btn in small_buttons:
            btn.setFixedHeight(42)
            btn.setMinimumWidth(72)

        layout.addWidget(brand)
        layout.addWidget(title_container)
        layout.addStretch(1)
        layout.addWidget(joint_group)
        layout.addSpacing(4)
        layout.addWidget(self.btn_open_video)
        layout.addWidget(self.btn_camera)
        layout.addWidget(self.btn_start)
        layout.addWidget(self.btn_pause_video)
        layout.addWidget(self.btn_pause_camera)
        layout.addWidget(self.btn_reset)
        layout.addWidget(self.btn_exit)

        return bar

    def _build_bottom_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("BottomBar")
        bar.setFixedHeight(142)

        layout = QGridLayout(bar)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(8)

        score_box = QFrame()
        score_box.setObjectName("ScoreBox")

        score_layout = QHBoxLayout(score_box)
        score_layout.setContentsMargins(12, 6, 12, 6)
        score_layout.setSpacing(4)

        self.score_label = QLabel("0")
        self.score_label.setObjectName("ScoreNumber")

        suffix = QLabel("/100")
        suffix.setObjectName("ScoreSuffix")

        score_layout.addWidget(self.score_label)
        score_layout.addWidget(suffix)

        self.score_bar = QProgressBar()
        self.score_bar.setRange(0, 100)
        self.score_bar.setValue(0)
        self.score_bar.setTextVisible(False)
        self.score_bar.setFixedHeight(14)

        self.level_card = SmallMetric("Status", "Not Started")
        self.ref_card = SmallMetric("Ref Angle", "--")
        self.cam_card = SmallMetric("Cam Angle", "--")
        self.avg_card = SmallMetric("Average", "0")
        self.best_card = SmallMetric("Best", "0")
        self.frames_card = SmallMetric("Frames", "0")

        self.feedback_label = QLabel("Load a reference video and open the camera. Start with elbow tracking and keep the shoulder, elbow, and wrist fully visible.")
        self.feedback_label.setObjectName("FeedbackText")
        self.feedback_label.setWordWrap(True)

        layout.addWidget(score_box, 0, 0, 2, 1)
        layout.addWidget(self.score_bar, 0, 1, 1, 6)

        layout.addWidget(self.level_card, 1, 1)
        layout.addWidget(self.ref_card, 1, 2)
        layout.addWidget(self.cam_card, 1, 3)
        layout.addWidget(self.avg_card, 1, 4)
        layout.addWidget(self.best_card, 1, 5)
        layout.addWidget(self.frames_card, 1, 6)

        layout.addWidget(self.feedback_label, 2, 0, 1, 7)

        layout.setColumnStretch(0, 0)
        for i in range(1, 7):
            layout.setColumnStretch(i, 1)

        return bar

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget#Root {
                background: #F5F5F7;
                color: #111827;
                font-family: 'SF Pro Display', 'Inter', 'Segoe UI', 'PingFang SC', Arial;
                font-size: 13px;
            }

            QFrame#TopBar,
            QFrame#VideoCard,
            QFrame#BottomBar {
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 18px;
            }

            QFrame#TopBar {
                background: #FFFFFF;
            }

            QLabel#BrandMark {
                background: #EAF4FF;
                color: #007AFF;
                border: 1px solid #D1E9FF;
                border-radius: 13px;
                font-size: 18px;
                font-weight: 950;
            }

            QWidget#TitleContainer {
                background: transparent;
                border: 0px;
            }

            QLabel#AppTitle {
                color: #111827;
                font-size: 22px;
                font-weight: 900;
                letter-spacing: -0.5px;
            }

            QLabel#SubTitle {
                color: #6B7280;
                font-size: 12px;
            }

            QFrame#JointGroup {
                background: #FFFFFF;
                border: 1px solid #D1D5DB;
                border-radius: 16px;
            }

            QFrame#JointGroup:hover {
                border: 1px solid #007AFF;
                background: #FFFFFF;
            }

            QLabel#FieldLabel {
                color: #374151;
                font-weight: 900;
                font-size: 13px;
            }

            QLabel#ComboArrow {
                color: #6B7280;
                font-size: 17px;
                font-weight: 900;
                padding-bottom: 2px;
            }

            QComboBox#JointCombo {
                background: transparent;
                border: 0px;
                color: #111827;
                min-height: 40px;
                padding: 0 2px;
                font-weight: 850;
                font-size: 14px;
            }

            QComboBox#JointCombo:hover {
                color: #007AFF;
            }

            QComboBox#JointCombo::drop-down {
                border: 0px;
                width: 0px;
            }

            QComboBox#JointCombo::down-arrow {
                image: none;
                width: 0px;
                height: 0px;
            }

            QComboBox#JointCombo QAbstractItemView {
                background: #FFFFFF;
                border: 1px solid #D1D5DB;
                border-radius: 10px;
                color: #111827;
                selection-background-color: #EAF4FF;
                selection-color: #007AFF;
                outline: 0;
                padding: 6px;
            }

            QPushButton {
                background: #FFFFFF;
                border: 1px solid #D1D5DB;
                border-radius: 14px;
                color: #111827;
                min-height: 40px;
                padding: 0 12px;
                font-weight: 850;
            }

            QPushButton:hover {
                background: #F3F4F6;
                border: 1px solid #AAB2C0;
            }

            QPushButton:pressed {
                background: #E5E7EB;
                border: 1px solid #9CA3AF;
            }

            QPushButton#PrimaryButton {
                background: #007AFF;
                border: 1px solid #007AFF;
                color: #FFFFFF;
                font-weight: 950;
            }

            QPushButton#PrimaryButton:hover {
                background: #006EE6;
                border: 1px solid #006EE6;
            }

            QPushButton#PrimaryButton:pressed {
                background: #005FCC;
                border: 1px solid #005FCC;
            }

            QLabel#PanelTitle {
                color: #111827;
                font-size: 15px;
                font-weight: 900;
            }

            QLabel#PanelSubtitle {
                color: #6B7280;
                font-size: 12px;
            }

            QLabel#Badge {
                background: #F3F4F6;
                border: 1px solid #D1D5DB;
                color: #4B5563;
                border-radius: 6px;
                font-weight: 800;
                font-size: 12px;
            }

            QLabel#Badge[state="live"] {
                background: #ECFDF3;
                border: 1px solid #B7F0C1;
                color: #1F9D55;
            }

            QLabel#VideoLabel {
                background: #F9FAFB;
                border: 1px solid #E5E7EB;
                border-radius: 14px;
                color: #9CA3AF;
                font-size: 18px;
                font-weight: 800;
            }

            QFrame#ScoreBox {
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 14px;
            }

            QLabel#ScoreNumber {
                color: #111827;
                font-size: 46px;
                font-weight: 950;
                letter-spacing: -2px;
            }

            QLabel#ScoreSuffix {
                color: #6B7280;
                font-size: 16px;
                font-weight: 900;
                padding-top: 17px;
            }

            QProgressBar {
                background: #E5E7EB;
                border: 0px;
                border-radius: 7px;
            }

            QProgressBar::chunk {
                border-radius: 7px;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0A84FF,
                    stop:1 #64D2FF
                );
            }

            QFrame#SmallMetric {
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
            }

            QLabel#MetricLabel {
                color: #9CA3AF;
                font-size: 11px;
                font-weight: 900;
            }

            QLabel#MetricValue {
                color: #111827;
                font-size: 16px;
                font-weight: 900;
            }

            QLabel#FeedbackText {
                color: #374151;
                background: #F9FAFB;
                border: 1px solid #E5E7EB;
                border-radius: 10px;
                padding: 8px 10px;
                font-size: 12px;
            }

            QStatusBar {
                background: #F5F5F7;
                color: #6B7280;
                border: 0px;
                font-size: 12px;
            }

            QMessageBox {
                background: #FFFFFF;
                color: #111827;
            }

            QMessageBox QLabel {
                color: #111827;
            }

            QMessageBox QPushButton {
                background: #F9FAFB;
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                padding: 6px 14px;
                color: #111827;
            }

            QMessageBox QPushButton:hover {
                background: #EAF4FF;
                border: 1px solid #007AFF;
                color: #007AFF;
            }
            """
        )

    def change_joint(self) -> None:
        key = self.joint_combo.currentData()
        self.current_preset = JOINT_PRESETS[key]

        if self.thread_vedio:
            self.thread_vedio.set_angle_tuple(self.current_preset.points)

        if self.thread_camera:
            self.thread_camera.set_angle_tuple(self.current_preset.points)

        if self.thread_check:
            self.thread_check.joint_name = self.current_preset.name

        self.feedback_label.setText(f"Current joint: {self.current_preset.name}. {self.current_preset.description}")

    def openfile(self) -> None:
        img_name, img_type = QFileDialog.getOpenFileName(
            self,
            "Open Reference Video",
            str(ROOT),
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)",
        )

        if not img_name:
            return

        if self.thread_vedio and self.thread_vedio.isRunning():
            self.thread_vedio.stop()
            self.thread_vedio.wait(1000)

        self.thread_vedio = MyVedioThread(img_name, img_type, self.current_preset.points)
        self.thread_vedio.frame_signal.connect(self.reference_panel.set_image)
        self.thread_vedio.status_signal.connect(self.statusBar().showMessage)
        self.thread_vedio.start()

        self.reference_panel.badge.setText("Loading")
        self.statusBar().showMessage(f"Reference video loaded: {Path(img_name).name}")

    def opencamera(self) -> None:
        if self.thread_camera and self.thread_camera.isRunning():
            QMessageBox.information(self, "Notice", "The camera is already open.")
            return

        self.thread_camera = MyCameraThread(self.current_preset.points)
        self.thread_camera.frame_signal.connect(self.camera_panel.set_image)
        self.thread_camera.status_signal.connect(self.statusBar().showMessage)
        self.thread_camera.start()

        self.camera_panel.badge.setText("Loading")

    def begin_to_check(self) -> None:
        if not self.thread_vedio or not self.thread_vedio.isRunning():
            QMessageBox.warning(self, "Reference Video Missing", "Please click Load Ref first.")
            return

        if not self.thread_camera or not self.thread_camera.isRunning():
            QMessageBox.warning(self, "Camera Missing", "Please click Open Cam first.")
            return

        if self.thread_check and self.thread_check.isRunning():
            self.thread_check.configure(self.thread_vedio, self.thread_camera, self.current_preset.name)
            self.thread_check.resume()
        else:
            self.thread_check = MyCheckThread(self.thread_vedio, self.thread_camera, self.current_preset.name)
            self.thread_check.result_signal.connect(self.update_feedback)
            self.thread_check.start()

        self.statusBar().showMessage("Analysis started. Keep the selected joint fully visible.")

    def update_feedback(self, result) -> None:
        self.score_bar.setValue(result.score)
        self.score_label.setText(str(result.score))
        self.level_card.set_value(result.level)
        self.feedback_label.setText(result.message)

        ref = getattr(self.thread_vedio, "angle", None) if self.thread_vedio else None
        cam = getattr(self.thread_camera, "angle", None) if self.thread_camera else None

        ref_text = "--" if ref is None else f"{ref:.1f}°"
        cam_text = "--" if cam is None else f"{cam:.1f}°"

        self.ref_card.set_value(ref_text)
        self.cam_card.set_value(cam_text)

        self.score_label.setStyleSheet(f"color: {result.color};")

        self.stats.add(result.score)
        self.avg_card.set_value(str(self.stats.average))
        self.best_card.set_value(str(self.stats.best))
        self.frames_card.set_value(str(self.stats.frames))

    def toggle_video(self) -> None:
        if not self.thread_vedio:
            return

        if self.thread_vedio.isPause:
            self.thread_vedio.resume()
            self.btn_pause_video.setText("Pause Ref")
        else:
            self.thread_vedio.pause()
            self.btn_pause_video.setText("Resume Ref")

    def toggle_camera(self) -> None:
        if not self.thread_camera:
            return

        if self.thread_camera.isPause:
            self.thread_camera.resume()
            self.btn_pause_camera.setText("Pause Cam")
        else:
            self.thread_camera.pause()
            self.btn_pause_camera.setText("Resume Cam")

    def reset_stats(self) -> None:
        self.stats.reset()

        self.score_bar.setValue(0)
        self.score_label.setText("0")
        self.score_label.setStyleSheet("")

        self.level_card.set_value("Reset")
        self.feedback_label.setText("Statistics have been cleared. You can start a new analysis.")
        self.ref_card.set_value("--")
        self.cam_card.set_value("--")
        self.avg_card.set_value("0")
        self.best_card.set_value("0")
        self.frames_card.set_value("0")

    def closeEvent(self, event) -> None:
        for thread in (self.thread_check, self.thread_vedio, self.thread_camera):
            if thread and thread.isRunning():
                thread.stop()
                thread.wait(1200)

        event.accept()