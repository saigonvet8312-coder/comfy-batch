"""Danh sach model cho dropdown. Them model moi bang cach them 1 muc vao MODELS.
min_bytes: dung luong toi thieu de coi file la day du (tranh file tai do)."""

MODELS = {
    "SDXL (mặc định, nhanh)": {
        "file": "sdxl.safetensors",
        "url": "https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors",
        "min_bytes": 6_500_000_000,
        "steps": 25, "cfg": 7.0, "sampler": "euler", "scheduler": "normal",
        "latent": "EmptyLatentImage",
    },
    "FLUX.1 schnell (nét hơn, bám prompt tốt hơn)": {
        "file": "flux1-schnell-fp8.safetensors",
        "url": "https://huggingface.co/Comfy-Org/flux1-schnell/resolve/main/flux1-schnell-fp8.safetensors",
        "min_bytes": 17_000_000_000,
        "steps": 4, "cfg": 1.0, "sampler": "euler", "scheduler": "simple",
        "latent": "EmptySD3LatentImage",
    },
}
