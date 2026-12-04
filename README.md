# comfy-batch

Tao hang loat anh text-to-image bang ComfyUI tren Google Colab (GPU T4), co giao dien nho de dan prompt, chon ti le 9:16 hoac 16:9, tai zip ve may (khong dung Google Drive).

## Cach dung
1. Mo `colab.ipynb` tren Colab: https://colab.research.google.com/github/saigonvet8312-coder/comfy-batch/blob/main/colab.ipynb
2. Chon Runtime > Change runtime type > T4 GPU.
3. Chay O 1 (cai dat, chi can lam 1 lan moi phien).
4. Chay O 2: hien giao dien. Dan prompt (moi dong 1 prompt), chon ti le, bam "Bat dau tao".
5. Xong thi bam "Tai zip ve may".

## Chay bang dong lenh (khong can UI)
    python generate.py --ratio 9:16 --prompts prompts.txt --steps 25

## Luu y
- Moi lan bam "Bat dau tao", anh cu bi xoa. Hay tai zip truoc khi chay dot tiep theo.
- Phien Colab mien phi co the bi ngat; nen chia thanh cac dot 30-40 prompt.
