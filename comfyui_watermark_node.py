import os
from ffmpeg_watermark import FFmpegWatermark


class ComfyUIWatermarkNode:
    """
    ComfyUI 水印节点包装器，使用第三方 ffmpeg-watermark 包
    将 PNG 水印烧录到现成 MP4（VHS_FILENAMES）文件。
    · position : upperLeft  / upperRight / lowerLeft / lowerRight / center
    · opacity  : 0–1        0=完全透明，1=不透明
    · scale    : 0–1        0.3 表示缩到 30% 原始尺寸
    · padding  : 0–1        0.03 表示左右或上下留 3% 画面宽高
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Video Combine 输出
                "filenames": ("VHS_FILENAMES",),
                "watermark_path": ("STRING", {"default": "watermark.png"}),
                "position": (("upperLeft", "upperRight", "lowerLeft",
                              "lowerRight", "center"), {"default": "lowerRight"}),
                "opacity": ("FLOAT", {"default": 0.9, "min": 0, "max": 1, "step": 0.01}),
                "scale": ("FLOAT", {"default": 0.3, "min": 0.05, "max": 1, "step": 0.05}),
                "padding": ("FLOAT", {"default": 0.03, "min": 0, "max": 0.2, "step": 0.01}),
                "preset": (("h264_nvenc", "libx264", "copy"), {"default": "copy"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("file_path",)
    CATEGORY = "goenhance"
    FUNCTION = "execute"

    def execute(self, filenames, watermark_path,
                position, opacity, scale, padding, preset):
        """
        执行水印添加，使用第三方 ffmpeg-watermark 包
        """
        # 1️⃣ 取最新 MP4 绝对路径
        root, files = filenames
        src_video_path = files[-1] if os.path.isabs(
            files[-1]) else os.path.join(root, files[-1])

        if not os.path.exists(src_video_path):
            raise FileNotFoundError(f"源视频文件不存在: {src_video_path}")

        if not os.path.exists(watermark_path):
            raise FileNotFoundError(f"水印文件不存在: {watermark_path}")

        # 2️⃣ 使用第三方包添加水印
        try:
            output_path = FFmpegWatermark.add_watermark(
                src_video_path=src_video_path,
                watermark_path=watermark_path,
                position=position,
                opacity=opacity,
                scale=scale,
                padding=padding,
                preset=preset
            )

            return (output_path,)

        except Exception as e:
            raise RuntimeError(f"添加水印失败: {str(e)}")
