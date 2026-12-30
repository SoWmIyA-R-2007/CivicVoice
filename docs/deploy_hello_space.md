# Put the hello app online

Rules checked on 29 December 2026 in the [ZeroGPU docs](https://huggingface.co/docs/hub/spaces-zerogpu): a free personal account can host 2 ZeroGPU Spaces if its email is verified and it is **more than 30 days old**. Daily GPU time is 5 minutes for a signed-in free user and 2 minutes for a visitor who is not signed in.

1. Sign in at huggingface.co and check that your email is verified.
2. Open https://huggingface.co/new-space.
3. Name: `civicvoice-hello`. SDK: **Gradio**, blank template. Hardware: **ZeroGPU**. Visibility: Public.
4. In the Space, open **Files**, then **Add file > Upload files**.
5. Upload the three files from `hf_spaces/hello/`: `app.py`, `requirements.txt` and `README.md`. Commit.
6. Wait for **Running**, enter a name and submit. The result should name an NVIDIA GPU.
7. Save the Space link and the result in `docs/decisions.md`.

If ZeroGPU is not offered, the account is probably under 30 days old. Use the other team member's account, or wait. Do not buy a plan.
