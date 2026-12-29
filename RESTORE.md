# Líu Lo English – restore kit
unzip LiuLo_full_kit.zip -d /home/claude/liulo
pip install --break-system-packages kokoro-onnx faster-whisper librosa praat-parselmouth rembg[cpu] demucs
# Kokoro: github.com/thewh1teagle/kokoro-onnx releases model-files-v1.0 -> /home/claude/tts/kokoro-v1.0.onnx, voices-v1.0.bin
# rembg model: github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx -> /root/.u2net/
# Demucs vocals: huggingface.co/dokodesuka/htdemucs_ft  04573f0d-f3cf25b2.th -> liulo/models/demucs/
# torch CPU: pip install torch --index-url https://download.pytorch.org/whl/cpu
# Spelling letters = letters_final_loud (old approved letters cut from Day 17 video; F,J,Q,W,Z generated)
# Render: python3 render.py topics.day22 out/NAME ; review: python3 render_review.py out/NAME

- Child voice: copy `tts_models/kitten08/` into the workspace (`/home/claude/liulo/tts_models/kitten08`); used by `lib_tts.kid()`. Needs `onnxruntime` and `kokoro-onnx`.
