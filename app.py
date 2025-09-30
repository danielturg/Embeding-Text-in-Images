import streamlit as st
from PIL import Image
import numpy as np
import io

st.set_page_config(page_title="Image Text Embedder/Reader", layout="centered")

st.title("📄 Image Text Embedder / Reader")

# --- Upload image ---
uploaded_file = st.file_uploader("Upload a PNG image", type=["png"])
if uploaded_file:
    img = Image.open(uploaded_file).convert("RGB")
    arr = np.array(img, dtype=np.uint8)

    # --- Choose mode ---
    mode = st.radio("Select Mode", ["Embed Text", "Read Text"])

    if mode == "Embed Text":
        text = st.text_area("Enter the text to embed here:")
        if st.button("Embed"):
            if not text.strip():
                st.warning("Please enter some text to embed.")
            else:
                # --- Make blue channel odd ---
                blue = arr[:, :, 2]
                blue[blue % 2 == 0] += 1
                arr[:, :, 2] = blue

                # --- Convert text to binary ---
                def text_to_binary(s):
                    return "".join(format(ord(c), "08b") for c in s)
                bin_str = text_to_binary(text)
                num_of_bits = len(bin_str)

                # --- Header + payload ---
                header = format(num_of_bits, "016b")
                full_bits = header + bin_str

                # --- Embed bits ---
                flat_blue = arr[:, :, 2].flatten()
                if len(full_bits) > len(flat_blue):
                    st.error("Text is too long for this image!")
                else:
                    for i, bit in enumerate(full_bits):
                        if bit == "1":
                            if flat_blue[i] % 2 == 0:
                                flat_blue[i] += 1
                        else:
                            if flat_blue[i] % 2 == 1:
                                flat_blue[i] -= 1
                    arr[:, :, 2] = flat_blue.reshape(arr.shape[0], arr.shape[1])

                    out_img = Image.fromarray(arr)
                    buf = io.BytesIO()
                    out_img.save(buf, format="PNG")
                    st.download_button(
                        label="Download Embedded Image",
                        data=buf,
                        file_name="text_embedded.png",
                        mime="image/png"
                    )
                    st.success("✅ Text embedded successfully!")

    else:  # Read Text
        if st.button("Read"):
            flat_blue = arr[:, :, 2].flatten()
            # Header
            header_bits = "".join("1" if val % 2 == 1 else "0" for val in flat_blue[:16])
            num_of_bits = int(header_bits, 2)
            payload_bits = "".join("1" if val % 2 == 1 else "0" for val in flat_blue[16:16 + num_of_bits])

            # Convert bits to text
            def binary_to_text(bits):
                chars = [chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8)]
                return "".join(chars)

            decoded_text = binary_to_text(payload_bits)
            st.text_area("Decoded Text", decoded_text, height=200)
