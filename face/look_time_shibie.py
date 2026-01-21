import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
import time
import os

# 情绪标签（与原仓库模型输出对应）
EMOTION_LABELS = ["愤怒", "恶心", "恐惧", "快乐", "悲伤", "惊讶", "自然"]


class RealtimeEmotionDetector:
    def __init__(self, model_path, detect_interval=10):
        # 加载预训练模型（原仓库server目录下的emotion_model.h5）
        self.model = load_model(model_path)
        print("模型加载成功")

        # 加载OpenCV人脸检测器（Haar级联分类器，无需额外安装）
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        # 初始化摄像头（0为默认摄像头）
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise IOError("无法打开摄像头")

        # 初始化情绪计数器（通过专用函数）
        self.emotion_count = self._init_emotion_count()
        # 记录程序启动时间（用于保存结果时标记）
        self.start_time = time.strftime("%Y%m%d_%H%M%S")

        # 新增：识别间隔（秒）和上次识别时间
        self.detect_interval = detect_interval  # 识别间隔，默认10秒
        self.last_detect_time = time.time()  # 上次识别的时间戳
        # 保存上次识别的结果，用于非识别时段显示
        self.last_emotion_result = None

    def _init_emotion_count(self):
        """
        初始化情绪计数字典
        功能：为每种情绪创建初始计数（默认为0）
        返回：包含所有情绪的计数字典
        """
        return {emotion: 0 for emotion in EMOTION_LABELS}

    def _update_emotion_count(self, emotion):
        """
        更新情绪计数
        功能：根据识别出的情绪，递增对应计数
        参数：emotion - 识别出的情绪标签（需在EMOTION_LABELS中）
        """
        if emotion in self.emotion_count:
            self.emotion_count[emotion] += 1
        else:
            print(f"警告：未知情绪 '{emotion}'，未记录计数")

    def _get_emotion_count(self):
        """
        获取当前情绪计数
        功能：返回所有情绪的累计计数
        返回：情绪计数字典（深拷贝，避免外部修改内部数据）
        """
        return self.emotion_count.copy()

    def _save_emotion_count(self, save_dir="./emotion_count_logs"):
        """
        保存情绪计数结果
        功能：将累计计数、运行时间等信息保存到文件，支持自动创建目录
        参数：save_dir - 保存日志的目录（默认在当前目录创建emotion_count_logs）
        """
        # 创建保存目录（不存在则创建）
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # 记录结束时间和总运行时长
        end_time = time.strftime("%Y%m%d_%H%M%S")
        total_time = time.time() - time.mktime(time.strptime(self.start_time, "%Y%m%d_%H%M%S"))
        total_minutes = total_time / 60

        # 计算总识别次数和各情绪占比
        total_count = sum(self.emotion_count.values())
        emotion_ratio = {
            emo: (count / total_count * 100) if total_count > 0 else 0
            for emo, count in self.emotion_count.items()
        }

        # 日志文件名（包含启动时间，避免重复）
        log_filename = f"emotion_count_{self.start_time}.txt"
        log_path = os.path.join(save_dir, log_filename)

        # 写入日志内容
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("=" * 50 + "\n")
            f.write(f"情绪识别计数日志\n")
            f.write(f"启动时间：{self.start_time}\n")
            f.write(f"结束时间：{end_time}\n")
            f.write(f"总运行时长：{total_minutes:.2f} 分钟\n")
            f.write(f"识别间隔：{self.detect_interval} 秒\n")
            f.write(f"总识别次数：{total_count} 次\n")
            f.write("=" * 50 + "\n")
            f.write("各情绪识别统计：\n")
            for emotion in EMOTION_LABELS:
                count = self.emotion_count[emotion]
                ratio = emotion_ratio[emotion]
                f.write(f"{emotion}：{count} 次（占比：{ratio:.2f}%）\n")
            f.write("=" * 50 + "\n")

        print(f"\n情绪计数日志已保存至：{log_path}")
        return log_path

    def preprocess_frame(self, frame):
        """预处理单帧图像，与原仓库EmotionPredict.js逻辑保持一致"""
        # 转为灰度图
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # 检测人脸
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(100, 100)  # 适当调大最小人脸尺寸，减少误检
        )
        return gray, faces

    def preprocess_face(self, face_gray):
        """处理单个人脸区域，匹配模型输入要求"""
        # 调整尺寸为48x48（与原仓库一致）
        resized = cv2.resize(face_gray, (48, 48))
        # 归一化到0-1区间
        normalized = resized / 255.0
        # 扩展维度为(1, 48, 48, 1)，匹配模型输入形状
        input_data = np.expand_dims(np.expand_dims(normalized, axis=-1), axis=0)
        return input_data

    def run(self):
        print(f"开始实时情绪识别（识别间隔：{self.detect_interval}秒，按 'q' 退出）")
        print("情绪计数功能已启用，退出时自动保存统计结果\n")
        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("无法获取图像帧，退出...")
                    break

                # 镜像翻转画面（更符合自然视角）
                frame = cv2.flip(frame, 1)
                # 预处理并检测人脸（仅检测人脸，不做识别）
                gray_frame, faces = self.preprocess_frame(frame)

                # 获取当前时间
                current_time = time.time()
                # 判断是否达到识别间隔
                if current_time - self.last_detect_time >= self.detect_interval:
                    # 重置上次识别时间
                    self.last_detect_time = current_time
                    # 初始化本次识别结果
                    self.last_emotion_result = None

                    # 处理每个人脸
                    for (x, y, w, h) in faces:
                        # 提取人脸区域（灰度图）
                        face_roi = gray_frame[y:y + h, x:x + w]
                        # 预处理人脸用于模型输入
                        input_data = self.preprocess_face(face_roi)
                        # 模型预测
                        predictions = self.model.predict(input_data, verbose=0)[0]
                        # 获取最高概率的情绪
                        emotion_idx = np.argmax(predictions)
                        emotion = EMOTION_LABELS[emotion_idx]
                        confidence = predictions[emotion_idx]

                        # 保存本次识别结果
                        self.last_emotion_result = {
                            "x": x, "y": y, "w": w, "h": h,
                            "emotion": emotion, "confidence": confidence
                        }

                        # 更新情绪计数
                        self._update_emotion_count(emotion)

                        # 打印结果到控制台（包含时间戳和当前计数）
                        timestamp = time.strftime("%H:%M:%S")
                        current_count = self._get_emotion_count()[emotion]
                        print(f"[{timestamp}] 检测到人脸：{emotion}（置信度：{confidence:.4f}）| 累计：{current_count} 次")

                # 绘制画面（无论是否识别，都绘制人脸框和情绪标签）
                if self.last_emotion_result and len(faces) > 0:
                    # 使用上次识别的结果绘制
                    res = self.last_emotion_result
                    cv2.rectangle(frame, (res["x"], res["y"]), (res["x"] + res["w"], res["y"] + res["h"]), (0, 255, 0),
                                  2)
                    # 显示情绪标签和倒计时
                    next_detect = self.detect_interval - (current_time - self.last_detect_time)
                    label = f"{res['emotion']} ({res['confidence']:.2f}) | 下次识别：{next_detect:.1f}s"
                    cv2.putText(
                        frame, label, (res["x"], res["y"] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
                    )
                elif len(faces) > 0:
                    # 有检测到人脸但还未进行识别
                    for (x, y, w, h) in faces:
                        next_detect = self.detect_interval - (current_time - self.last_detect_time)
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        label = f"等待识别 | 下次识别：{next_detect:.1f}s"
                        cv2.putText(
                            frame, label, (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
                        )

                # 显示实时画面
                cv2.imshow("实时情绪识别（10秒/次）", frame)

                # 按'q'退出
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        finally:
            # 释放资源
            self.cap.release()
            cv2.destroyAllWindows()

            # 打印最终计数统计
            print("\n" + "=" * 50)
            print("实时情绪识别程序已退出")
            print("=" * 50)
            print("最终情绪识别统计：")
            final_count = self._get_emotion_count()
            for emotion in EMOTION_LABELS:
                print(f"{emotion}：{final_count[emotion]} 次")
            print("=" * 50)

            # 保存计数结果到文件
            self._save_emotion_count()
            print("资源已释放")


if __name__ == "__main__":
    # 模型路径（请替换为实际的emotion_model.h5路径）
    MODEL_PATH = "./emotion_model.h5"  # 例如：若模型在server目录，改为"../server/emotion_model.h5"
    try:
        # 创建检测器实例，指定识别间隔为10秒（可自行修改）
        detector = RealtimeEmotionDetector(MODEL_PATH, detect_interval=10)
        detector.run()
    except Exception as e:
        print(f"运行出错：{str(e)}")