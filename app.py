import streamlit as st
import math
from collections import Counter

st.set_page_config(page_title="Shannon vs Shannon-Fano", layout="wide")

st.title("📊 Shannon vs Shannon-Fano Coding Visualizer")

# =========================
# INPUT
# =========================
text = st.text_input("Masukkan Kalimat", value="BANANA")

# =========================
# LOGIKA
# =========================
def process_text(text):
    text = text.replace(" ", "")

    freq = Counter(text)
    total = sum(freq.values())

    symbols = list(freq.keys())
    probabilities = [freq[s] / total for s in symbols]
    prob_dict = dict(zip(symbols, probabilities))

    def entropy(probs):
        return -sum(p * math.log2(p) for p in probs)

    # ================= SHANNON =================
    def shannon(symbols, probs):
        data = sorted(zip(symbols, probs), key=lambda x: x[1], reverse=True)

        output = []
        codes = {}
        table = []

        # STEP 1
        output.append("### 1. Urutkan Berdasarkan Probabilitas")
        output.append("---")
        for s, p in data:
            output.append(f"{repr(s)} : {p:.4f}")

        # STEP 2
        output.append("\n### 2. Hitung Panjang Kode (li)")
        output.append("---")
        lengths = {}
        for s, p in data:
            li = math.ceil(-math.log2(p))
            lengths[s] = li
            output.append(f"{repr(s)} : {li}")

        # STEP 3
        output.append("\n### 3. Probabilitas Kumulatif (Pi)")
        output.append("---")
        cumulative = 0
        cumulative_dict = {}

        for s, p in data:
            cumulative_dict[s] = cumulative
            output.append(f"{repr(s)} : {cumulative:.4f}")
            cumulative += p

        # STEP 4
        output.append("\n### 4. Codeword")
        output.append("---")
        for s, p in data:
            Pi = cumulative_dict[s]
            li = lengths[s]

            value = Pi
            binary = ''
            for _ in range(li):
                value *= 2
                if value >= 1:
                    binary += '1'
                    value -= 1
                else:
                    binary += '0'

            codes[s] = binary

            table.append({
                "Simbol": s,
                "pi": round(p, 4),
                "li": li,
                "Pi": round(Pi, 4),
                "Code": binary
            })

            output.append(f"{repr(s)} : {binary}")

        return codes, output, table

    # ================= SHANNON-FANO =================
    def shannon_fano(symbols, probs):
        data = sorted(zip(symbols, probs), key=lambda x: x[1], reverse=True)
        codes = {s: '' for s, _ in data}

        output = []
        step_counter = 1

        # LANGKAH 1
        output.append("### Langkah 1: Urutkan Berdasarkan Probabilitas")
        output.append("---")
        output.append("📌 Tujuan: Menyusun simbol dari probabilitas terbesar ke terkecil")

        for s, p in data:
            output.append(f"{repr(s)} : {p:.4f}")

        # mapping judul langkah
        step_titles = [
            "Pembagian pertama",
            "Bagi grup kedua",
            "Bagi lagi",
            "Pembagian lanjutan",
            "Pembagian lanjutan berikutnya"
        ]

        def split(data):
            nonlocal step_counter

            if len(data) <= 1:
                return

            if step_counter <= len(step_titles):
                title = step_titles[step_counter - 1]
            else:
                title = f"Pembagian ke-{step_counter}"

            output.append(f"\n### Langkah {step_counter + 1}: {title}")
            output.append("---")
            output.append("📌 Tujuan: Membagi probabilitas mendekati seimbang")

            total = sum(p for _, p in data)
            acc = 0

            for i in range(len(data)):
                acc += data[i][1]
                if acc >= total / 2:
                    split_index = i
                    break

            left = data[:split_index+1]
            right = data[split_index+1:]

            output.append(f"Grup 1: {[s for s,_ in left]} (Σ={sum(p for _,p in left):.2f})")
            output.append(f"Grup 2: {[s for s,_ in right]} (Σ={sum(p for _,p in right):.2f})")
            output.append("➡️ Kode: Grup1 → 0 | Grup2 → 1")

            for s, _ in left:
                codes[s] += '0'
            for s, _ in right:
                codes[s] += '1'

            step_counter += 1

            split(left)
            split(right)

        split(data)

        table = []
        for s, p in data:
            table.append({
                "Simbol": s,
                "Prob": round(p, 4),
                "Code": codes[s]
            })

        return codes, output, table

    def avg_length(codes):
        return sum(len(codes[s]) * prob_dict[s] for s in codes)

    # ================= HITUNG =================
    H = entropy(probabilities)

    shannon_codes, shannon_steps, shannon_table = shannon(symbols, probabilities)
    fano_codes, fano_steps, fano_table = shannon_fano(symbols, probabilities)

    Ls = avg_length(shannon_codes)
    Lf = avg_length(fano_codes)

    Es = H / Ls
    Ef = H / Lf

    return freq, total, H, shannon_steps, fano_steps, shannon_table, fano_table, Ls, Lf, Es, Ef


# =========================
# BUTTON
# =========================
if st.button("Proses"):
    freq, total, H, shannon_steps, fano_steps, shannon_table, fano_table, Ls, Lf, Es, Ef = process_text(text)

    col1, col2 = st.columns(2)

    # ===== TABEL PROB =====
    with col1:
        st.subheader("📊 Tabel Probabilitas")
        table_data = []
        for s, f in freq.items():
            table_data.append({
                "Simbol": s,
                "Frekuensi": f,
                "Probabilitas": round(f/total, 4)
            })
        st.table(table_data)

    # ===== ENTROPY =====
    with col2:
        st.subheader("📈 Entropy")
        st.metric("Nilai Entropy", f"{H:.4f}")

    # ===== TABS =====
    tab1, tab2, tab3 = st.tabs(["Shannon", "Shannon-Fano", "Perbandingan"])

    # ===== SHANNON =====
    with tab1:
        st.subheader("Step-by-Step Shannon")
        for line in shannon_steps:
            st.markdown(line)
        st.subheader("Tabel Shannon")
        st.table(shannon_table)

    # ===== FANO =====
    with tab2:
        st.subheader("Step-by-Step Shannon-Fano")
        for line in fano_steps:
            st.markdown(line)
        st.subheader("Tabel Shannon-Fano")
        st.table(fano_table)

    # ===== PERBANDINGAN =====
    with tab3:
        st.subheader("Perbandingan Efisiensi")

        st.write(f"Entropy = {H:.4f}")
        st.write(f"L Shannon = {Ls:.4f}")
        st.write(f"L Shannon-Fano = {Lf:.4f}")
        st.write(f"Efisiensi Shannon = {Es:.4f}")
        st.write(f"Efisiensi Shannon-Fano = {Ef:.4f}")

        if Es > Ef:
            st.success("Shannon lebih efisien")
        elif Ef > Es:
            st.success("Shannon-Fano lebih efisien")
        else:
            st.info("Efisiensi sama")