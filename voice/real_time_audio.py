import pyaudio
import numpy as np
import librosa
import pickle
import warnings

# 忽略无关警告
warnings.simplefilter("ignore")


# --------------------------
# 1. 加载预训练情绪模型
# --------------------------
def load_emotion_model(model_path="Speech_Emotions_Recognition_Model.pkl"):
    """
    加载预训练的语音情绪识别模型
    :param model_path: 模型文件路径
    :return: 加载成功的MLPClassifier模型
    """
    try:
        with open(model_path, "rb") as f:
            model = pickle.load(f)
        print(f"✅ 成功加载模型：{model_path}")
        return model
    except FileNotFoundError:
        print(f"❌ 错误：模型文件 {model_path} 未找到！请确保文件在当前目录下（由main.py训练生成）")
        exit(1)
    except Exception as e:
        print(f"❌ 加载模型失败：{str(e)}")
        exit(1)


# --------------------------
# 2. 特征提取（与训练逻辑一致）
# --------------------------
def extract_audio_features(audio_data, sample_rate=16000):
    """
    从实时音频数据中提取特征（mfcc+chroma+mel），与main.py训练逻辑完全一致
    :param audio_data: 音频数据（numpy数组，float32类型）
    :param sample_rate: 采样率（固定16000Hz，与训练一致）
    :return: 提取的特征向量（形状：(1, 特征数)，适配模型输入）
    """
    features = np.array([])

    # 1. 计算STFT（用于chroma特征）
    stft = np.abs(librosa.stft(audio_data))

    # 2. 提取MFCC特征（40维，取时间维度平均）
    mfcc = np.mean(librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=40).T, axis=0)
    features = np.hstack((features, mfcc))

    # 3. 提取Chroma特征（取时间维度平均）
    chroma = np.mean(librosa.feature.chroma_stft(S=stft, sr=sample_rate).T, axis=0)
    features = np.hstack((features, chroma))

    # 4. 提取Mel谱图特征（取时间维度平均）
    mel = np.mean(librosa.feature.melspectrogram(y=audio_data, sr=sample_rate).T, axis=0)
    features = np.hstack((features, mel))

    # 转为模型要求的输入形状（1个样本，N个特征）
    return features.reshape(1, -1)


# --------------------------
# 3. 实时录音+逐句分割+情绪识别
# --------------------------
def real_time_sentence_emotion_recognition(
        model,
        sample_rate=16000,
        chunk_size=1024,
        silence_threshold=0.001,
        silence_duration=0.5
):
    """
    实时逐句语音情绪识别
    :param model: 加载好的情绪识别模型
    :param sample_rate: 采样率（固定16000Hz）
    :param chunk_size: 每次读取的音频块大小
    :param silence_threshold: 静音能量阈值（低于此值视为静音）
    :param silence_duration: 判定为“一句结束”的静音持续时间（秒）
    """
    # 初始化PyAudio
    p = pyaudio.PyAudio()

    # 计算静音持续的帧数（用于判定句子结束）
    silence_frames = int(sample_rate * silence_duration)
    current_sentence = []  # 存储当前句子的音频数据
    silence_count = 0  # 静音帧数计数器
    is_recording = False  # 是否正在录制有效句子（避免空数据）

    # 打印启动提示
    print("\n" + "=" * 60)
    print("🎙️  实时逐句语音情绪识别已启动！")
    print(f"📌 规则：每说完一句话后停顿{silence_duration}秒以上，自动识别情绪")
    print(f"📌 支持情绪：calm（平静）、happy（快乐）、fearful（恐惧）、disgust（厌恶）")
    print("📌 停止方式：按 Ctrl+C 终止程序")
    print("=" * 60 + "\n")

    try:
        # 打开音频流（单声道、16位整数、16000Hz采样率）
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=sample_rate,
            input=True,
            frames_per_buffer=chunk_size
        )

        while True:
            # 1. 读取实时音频块（16位整数格式）
            audio_chunk = stream.read(chunk_size)
            # 转换为float32格式（归一化到[-1, 1]）
            audio_np = np.frombuffer(audio_chunk, dtype=np.int16).astype(np.float32) / 32768.0

            # 2. 计算音频块能量（RMS），判断是否为静音
            audio_rms = np.sqrt(np.mean(np.square(audio_np)))

            if audio_rms > silence_threshold:
                # 非静音：添加到当前句子，重置静音计数器
                current_sentence.append(audio_np)
                silence_count = 0
                is_recording = True
            else:
                # 静音：累加静音帧数，判断是否满足“句子结束”条件
                silence_count += chunk_size
                if is_recording and silence_count >= silence_frames:
                    # 3. 句子结束：处理当前句子并预测情绪
                    print("-" * 40)
                    print("🔍 检测到句子结束，正在识别情绪...")

                    # 拼接当前句子的所有音频块
                    sentence_audio = np.concatenate(current_sentence, axis=0)

                    # 提取特征
                    sentence_features = extract_audio_features(sentence_audio, sample_rate)

                    # 模型预测情绪
                    predicted_emotion = model.predict(sentence_features)[0]

                    # 输出结果（格式化显示）
                    emotion_map = {
                        "calm": "平静",
                        "happy": "快乐",
                        "fearful": "恐惧",
                        "disgust": "厌恶"
                    }
                    print(f"✅ 情绪识别结果：{predicted_emotion.upper()}（{emotion_map[predicted_emotion]}）")
                    print("-" * 40 + "\n")

                    # 重置状态，准备下一句
                    current_sentence = []
                    silence_count = 0
                    is_recording = False

    except KeyboardInterrupt:
        # 手动停止（Ctrl+C）
        print("\n" + "=" * 60)
        print("🛑 程序已手动停止")
    except Exception as e:
        print(f"\n❌ 运行出错：{str(e)}")
    finally:
        # 释放音频资源
        if "stream" in locals() and stream.is_active():
            stream.stop_stream()
            stream.close()
        p.terminate()
        print("🔌 音频资源已释放")


# --------------------------
# 4. 主函数（启动流程）
# --------------------------
if __name__ == "__main__":
    # 步骤1：加载预训练模型
    emotion_model = load_emotion_model()

    # 步骤2：启动实时逐句识别（可根据环境调整参数）
    real_time_sentence_emotion_recognition(
        model=emotion_model,
        sample_rate=16000,  # 固定与训练一致
        chunk_size=1024,  # 音频块大小（无需修改）
        silence_threshold=0.001,  # 静音阈值（噪音大时调大，如0.002）
        silence_duration=0.5  # 句子结束判定的静音时间（可改为0.3~0.7秒）
    )