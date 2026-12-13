import torch
from transformers import AutoTokenizer, AutoModel

from pathlib import Path

model_path = Path(__file__).resolve().parent / "static"
if not torch.cuda.is_available():
    raise RuntimeError("CUDA is unavailable. Check the NVIDIA driver and PyTorch installation.")

tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)

embedder = AutoModel.from_pretrained(
    model_path,
    local_files_only=True,
).to("cuda").eval()

if __name__ == "__main__":
    # Fictional news article for checking embedding accuracy and compression.
    ARTICLE = """
    Riverton's city council voted unanimously on Tuesday to expand its electric
    bus network after a six-month pilot reduced fuel costs and improved service
    reliability. The approved plan will replace 40 diesel buses with electric
    vehicles over the next two years and install charging equipment at two depots.
    The first 15 buses are expected to enter service in September, with the rest
    arriving in stages through the following year.
    """

    input = tokenizer(ARTICLE, return_tensors="pt", max_length=512, truncation=True).to("cuda")

    with torch.inference_mode():
        embeddings = embedder(**input)

    print("Embeddings shape:", embeddings.last_hidden_state.mean(dim=1))
