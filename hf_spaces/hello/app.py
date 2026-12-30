"""Phase 0 test app: proves that we can host a Gradio app and get a ZeroGPU GPU."""
import gradio as gr

try:
    import spaces
    gpu = spaces.GPU(duration=15)
except ImportError:  # running on a laptop
    def gpu(fn):
        return fn


@gpu
def check(name):
    try:
        import torch
        device = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no GPU"
    except ImportError:
        device = "no GPU (torch is not installed)"
    return f"வணக்கம் / नमस्ते / Hello {(name or '').strip() or 'friend'}!\nRunning on: {device}"


demo = gr.Interface(
    fn=check,
    inputs=gr.Textbox(label="Your name"),
    outputs=gr.Textbox(label="Result"),
    title="CivicVoice AI: hosting test",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()
