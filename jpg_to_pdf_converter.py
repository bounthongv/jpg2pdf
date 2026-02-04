import os
import sys
import re
from PIL import Image
from PyPDF2 import PdfReader, PdfWriter


def extract_page_number(filename):
    match = re.search(r'(\d{4})\.jpg$', filename, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return 0


def jpg_to_pdf(input_folder, output_pdf):
    image_files = sorted([f for f in os.listdir(input_folder) if f.lower().endswith(('.jpg', '.jpeg'))], key=extract_page_number)

    if not image_files:
        print("No JPG files found in the folder.")
        return False

    pdf_pages = []

    for image_file in image_files:
        image_path = os.path.join(input_folder, image_file)
        image = Image.open(image_path)

        if image.mode == 'RGBA':
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        import io
        pdf_bytes = io.BytesIO()
        image.save(pdf_bytes, format='PDF')
        pdf_bytes.seek(0)

        pdf_reader = PdfReader(pdf_bytes)
        pdf_pages.append(pdf_reader.pages[0])
        print(f"Converted: {image_file}")

    if pdf_pages:
        pdf_writer = PdfWriter()
        for page in pdf_pages:
            pdf_writer.add_page(page)

        output_path = os.path.join(input_folder, output_pdf)
        with open(output_path, 'wb') as f:
            pdf_writer.write(f)
        print(f"\nPDF saved to: {output_path}")
        return True

    return False


def merge_pdfs(input_folder, output_pdf, pdf_files=None):
    if pdf_files is None:
        pdf_files = sorted([f for f in os.listdir(input_folder) if f.lower().endswith('.pdf')], key=extract_page_number)

    if not pdf_files:
        print("No PDF files found in the folder.")
        return False

    pdf_writer = PdfWriter()

    for pdf_file in pdf_files:
        pdf_path = os.path.join(input_folder, pdf_file)
        pdf_reader = PdfReader(pdf_path)
        for page in pdf_reader.pages:
            pdf_writer.add_page(page)
        print(f"Added: {pdf_file}")

    output_path = os.path.join(input_folder, output_pdf)
    with open(output_path, 'wb') as f:
        pdf_writer.write(f)
    print(f"\nMerged PDF saved to: {output_path}")
    return True


if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))

    if len(sys.argv) > 1:
        if sys.argv[1] == "--merge-only":
            merge_pdfs(folder, "merged_output.pdf")
        else:
            print("Usage: python jpg_to_pdf_converter.py [--merge-only]")
    else:
        print("Converting JPG files to PDF...")
        jpg_to_pdf(folder, "converted.pdf")

        print("\nMerging all PDF files...")
        merge_pdfs(folder, "final_merged.pdf")

        temp_pdf = os.path.join(folder, "converted.pdf")
        if os.path.exists(temp_pdf):
            os.remove(temp_pdf)
            print(f"Removed temporary file: converted.pdf")
