# 1. Instalasi Library Tambahan untuk Ekstraksi Teks
!pip install python-docx PyPDF2

# 2. Import Library
import pandas as pd
from collections import Counter
from google.colab import files
import docx
import PyPDF2
from io import BytesIO
import re # Untuk pembersihan teks

## Mendefinisikan Fungsi untuk Ekstraksi Teks
def extract_text_from_docx(file_path):
    """Mengekstrak teks dari file DOCX."""
    document = docx.Document(file_path)
    return "\n".join([paragraph.text for paragraph in document.paragraphs])

def extract_text_from_pdf(file_path):
    """Mengekstrak teks dari file PDF."""
    text = ""
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page_num in range(len(reader.pages)):
            text += reader.pages[page_num].extract_text()
    return text

def get_file_extension(filename):
    """Mendapatkan ekstensi file."""
    return filename.split('.')[-1].lower()

## Fungsi Utama untuk Analisis
def analyze_uploaded_file():
    # 1. Unggah File
    print("Silakan unggah file dokumen (PDF atau DOCX):")
    uploaded = files.upload()

    if not uploaded:
        print("Tidak ada file yang diunggah. Program dibatalkan.")
        return

    # Ambil nama file pertama yang diunggah
    filename = list(uploaded.keys())[0]
    file_extension = get_file_extension(filename)
    full_text = ""

    # 2. Ekstraksi Teks Berdasarkan Tipe File
    try:
        if file_extension == 'docx':
            print(f"Mengolah file DOCX: {filename}")
            # Tulis data biner ke file sementara untuk diproses docx.Document
            with open(filename, 'wb') as f:
                f.write(uploaded[filename])
            full_text = extract_text_from_docx(filename)

        elif file_extension == 'pdf':
            print(f"Mengolah file PDF: {filename}")
            # Bekerja dengan data biner langsung dari memory (BytesIO)
            pdf_file = BytesIO(uploaded[filename])
            reader = PyPDF2.PdfReader(pdf_file)
            for page_num in range(len(reader.pages)):
                full_text += reader.pages[page_num].extract_text()
        
        else:
            print(f"Ekstensi file '{file_extension}' tidak didukung. Harap unggah .docx atau .pdf")
            return

    except Exception as e:
        print(f"Terjadi kesalahan saat mengekstrak teks: {e}")
        return

    if not full_text:
        print("Teks kosong atau gagal diekstrak.")
        return

    # 3. Pra-pemrosesan Data (Tokenisasi & Normalisasi)
    print("\nMelakukan pra-pemrosesan data...")
    # Menghapus karakter non-alfanumerik (kecuali spasi), mengubah ke huruf kecil
    # Menggunakan regex untuk pembersihan yang lebih baik
    cleaned_text = re.sub(r'[^a-z\s]', ' ', full_text.lower())
    
    # Memisahkan teks menjadi kata-kata (token)
    all_words = cleaned_text.split()
    
    # Membersihkan list dari string kosong jika ada
    all_words = [word for word in all_words if word]

    # 4. Menghitung Frekuensi Kata
    word_counts = Counter(all_words)

    # Menghapus stopwords umum (kata yang sering muncul namun kurang bermakna)
    # Anda bisa memperluas daftar ini jika diperlukan
    stopwords = ['dan', 'yang', 'di', 'dari', 'untuk', 'adalah', 'dengan', 'ke']
    for word in list(word_counts.keys()):
        if word in stopwords:
            del word_counts[word]

    # 5. Menampilkan Hasil (Top 5)
    df_frekuensi = pd.DataFrame(word_counts.items(), columns=['Kata', 'Frekuensi'])
    df_frekuensi = df_frekuensi.sort_values(by='Frekuensi', ascending=False)
    
    print("\n" + "="*40)
    print(f"=== Analisis Frekuensi Kata dari '{filename}' ===")
    print("="*40)
    print("Top 5 Kata Terpopuler:")
    print(df_frekuensi.head())
    print("="*40)

# 6. Jalankan Program
analyze_uploaded_file()
