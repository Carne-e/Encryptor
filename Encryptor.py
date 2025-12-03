import tkinter as tk
from tkinter import filedialog, messagebox
import random
from PIL import Image, ImageTk
import os

class ImageBlockCipher:
    def __init__(self, key, rows, cols):
        self.key = key
        self.rows = rows
        self.cols = cols

    def _get_permutation(self, total_blocks):
        indices = list(range(total_blocks))
        random.seed(self.key)
        random.shuffle(indices)
        return indices

    def process_image(self, image_path, output_path, mode='encrypt'):
        try:
            img = Image.open(image_path)
        except Exception as e:
            return False, str(e)

        w, h = img.size
        new_w = w - (w % self.cols)
        new_h = h - (h % self.rows)

        if w != new_w or h != new_h:
            img = img.resize((new_w, new_h))

        block_w = new_w // self.cols
        block_h = new_h // self.rows

        blocks = []
        for r in range(self.rows):
            for c in range(self.cols):
                box = (c * block_w, r * block_h, (c + 1) * block_w, (r + 1) * block_h)
                blocks.append(img.crop(box))

        total_blocks = len(blocks)
        permuted_indices = self._get_permutation(total_blocks)
        new_img = Image.new('RGB', (new_w, new_h))

        if mode == 'encrypt':
            for i in range(total_blocks):
                r_pos = i // self.cols
                c_pos = i % self.cols
                source_block = blocks[permuted_indices[i]]
                new_img.paste(source_block, (c_pos * block_w, r_pos * block_h))

        elif mode == 'decrypt':
            for i in range(total_blocks):
                current_block = blocks[i]
                original_idx = permuted_indices[i]
                orig_r = original_idx // self.cols
                orig_c = original_idx % self.cols
                new_img.paste(current_block, (orig_c * block_w, orig_r * block_h))

        try:
            new_img.save(output_path)
            return True, "Успішно!"
        except Exception as e:
            return False, str(e)

class CipherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Shuffler 2021")
        self.root.geometry("400x350")

        self.file_path = None

        self.lbl_info = tk.Label(root, text="Оберіть файл зображення:")
        self.lbl_info.pack(pady=5)

        self.btn_load = tk.Button(root, text="Обрати зображення", command=self.load_image)
        self.btn_load.pack(pady=5)

        self.lbl_file = tk.Label(root, text="Файл не обрано", fg="gray", wraplength=380)
        self.lbl_file.pack(pady=5)

        frame_settings = tk.Frame(root)
        frame_settings.pack(pady=10)

        tk.Label(frame_settings, text="Ключ (Key):").grid(row=0, column=0, padx=5)
        self.entry_key = tk.Entry(frame_settings, width=10)
        self.entry_key.insert(0, "2021")
        self.entry_key.grid(row=0, column=1, padx=5)

        tk.Label(frame_settings, text="Блоків (RxC):").grid(row=1, column=0, padx=5)
        self.entry_rows = tk.Entry(frame_settings, width=5)
        self.entry_rows.insert(0, "10")
        self.entry_rows.grid(row=1, column=1)

        tk.Label(frame_settings, text="x").grid(row=1, column=2)
        self.entry_cols = tk.Entry(frame_settings, width=5)
        self.entry_cols.insert(0, "10")
        self.entry_cols.grid(row=1, column=3)

        frame_actions = tk.Frame(root)
        frame_actions.pack(pady=20)

        self.btn_encrypt = tk.Button(frame_actions, text="Зашифрувати", command=lambda: self.process('encrypt'),
                                     bg="#ffcccc")
        self.btn_encrypt.pack(side=tk.LEFT, padx=10)

        self.btn_decrypt = tk.Button(frame_actions, text="Розшифрувати", command=lambda: self.process('decrypt'),
                                     bg="#ccffcc")
        self.btn_decrypt.pack(side=tk.LEFT, padx=10)

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg;*.jpeg;*.png;*.bmp")])
        if file_path:
            self.file_path = file_path
            self.lbl_file.config(text=os.path.basename(file_path), fg="black")

    def process(self, mode):
        if not self.file_path:
            messagebox.showwarning("Помилка", "Спочатку оберіть зображення!")
            return

        try:
            key = self.entry_key.get()
            rows = int(self.entry_rows.get())
            cols = int(self.entry_cols.get())
        except ValueError:
            messagebox.showerror("Помилка", "Кількість рядків і стовпців має бути числом.")
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG file", "*.png"), ("JPEG file", "*.jpg")]
        )

        if not save_path:
            return

        cipher = ImageBlockCipher(key, rows, cols)
        success, msg = cipher.process_image(self.file_path, save_path, mode)

        if success:
            messagebox.showinfo("Готово", f"Файл збережено:\n{save_path}")
        else:
            messagebox.showerror("Помилка", msg)


if __name__ == "__main__":
    root = tk.Tk()
    app = CipherApp(root)
    root.mainloop()