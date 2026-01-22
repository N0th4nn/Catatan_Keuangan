import streamlit as st
import json
from datetime import datetime
import uuid

# ================== CONFIG ==================
st.set_page_config(
    page_title="Catatan Pengeluaran",
    page_icon="💰",
    layout="centered"
)

# ================== CSS (LEVEL 2) ==================
st.markdown("""
<style>
.metric-card {
    background-color:#f5f7fa;
    padding:16px;
    border-radius:12px;
    margin-bottom:12px;
}
.transfer-card {
    border:1px solid #eee;
    padding:16px;
    border-radius:12px;
    margin-bottom:12px;
}
button {
    border-radius:8px !important;
}
</style>
""", unsafe_allow_html=True)

# ================== SESSION ==================
if "login" not in st.session_state:
    st.session_state.login = False

# ================== JSON UTILS ==================
def load_users():
    with open("users.json", "r") as f:
        return json.load(f)

def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)

def load_data():
    try:
        with open("data.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open("data.json", "w") as f:
        json.dump(data, f, indent=4)

# ================== HEADER ==================
st.markdown(
    "<h1 style='text-align:center;'>💰 Catatan Pengeluaran</h1>",
    unsafe_allow_html=True
)
st.caption("Kelola transfer, pengeluaran, dan arsip dengan rapi")

# ================== LOGIN / REGISTER ==================
if not st.session_state.login:
    tab1, tab2 = st.tabs(["Login", "Daftar Akun"])
    users = load_users()

    with tab1:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if username in users and users[username] == password:
                st.session_state.login = True
                st.session_state.user = username
                st.rerun()
            else:
                st.error("Username atau password salah")

    with tab2:
        new_user = st.text_input("Username baru")
        new_pass = st.text_input("Password baru", type="password")

        if st.button("Daftar"):
            if new_user == "" or new_pass == "":
                st.warning("Username & password wajib diisi")
            elif new_user in users:
                st.error("Username sudah digunakan")
            else:
                users[new_user] = new_pass
                save_users(users)
                st.success("Akun berhasil dibuat, silakan login")

# ================== DASHBOARD ==================
else:
    user = st.session_state.user
    data = load_data()

    if user not in data:
        data[user] = {"aktif": [], "arsip": []}
        save_data(data)

    menu = st.selectbox(
        "Menu",
        [
            "Tambah Transfer",
            "Pakai Transfer",
            "Transfer Aktif",
            "Arsip",
            "Ganti Password",
            "Logout"
        ]
    )

    # ---------- TAMBAH TRANSFER ----------
    if menu == "Tambah Transfer":
        st.subheader("➕ Tambah Transfer")
        jumlah = st.number_input("Jumlah Transfer", min_value=1)

        if st.button("Simpan"):
            data[user]["aktif"].append({
                "id": str(uuid.uuid4()),
                "tanggal": str(datetime.today().date()),
                "awal": jumlah,
                "sisa": jumlah,
                "pengeluaran": []
            })
            save_data(data)
            st.success("Transfer berhasil ditambahkan")
            st.rerun()

    # ---------- PAKAI TRANSFER ----------
    elif menu == "Pakai Transfer":
        if not data[user]["aktif"]:
            st.info("Tidak ada transfer aktif")
        else:
            transfer = st.selectbox(
                "Pilih Transfer",
                data[user]["aktif"],
                format_func=lambda x: f"{x['tanggal']} | Sisa Rp {x['sisa']:,}"
            )

            ket = st.text_input("Keterangan")
            jumlah = st.number_input("Jumlah Pengeluaran", min_value=1)

            if st.button("Simpan Pengeluaran"):
                if jumlah > transfer["sisa"]:
                    st.error("Jumlah melebihi sisa transfer")
                else:
                    transfer["sisa"] -= jumlah
                    transfer["pengeluaran"].append({
                        "tanggal": str(datetime.today().date()),
                        "ket": ket,
                        "jumlah": jumlah
                    })

                    if transfer["sisa"] == 0:
                        data[user]["aktif"].remove(transfer)
                        data[user]["arsip"].append(transfer)

                    save_data(data)
                    st.success("Pengeluaran dicatat")
                    st.rerun()

    # ---------- TRANSFER AKTIF ----------
    elif menu == "Transfer Aktif":
        st.subheader("📌 Transfer Aktif")

        if not data[user]["aktif"]:
            st.info("Tidak ada transfer aktif")
        else:
            for t in data[user]["aktif"]:
                st.markdown(
                    f"""
                    <div class="transfer-card">
                        <b>📅 Tanggal:</b> {t['tanggal']}<br>
                        <b>💰 Awal:</b> Rp {t['awal']:,}<br>
                        <b>🔻 Sisa:</b> Rp {t['sisa']:,}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # ---------- ARSIP ----------
    elif menu == "Arsip":
        st.subheader("🗄️ Arsip Transfer")

        if not data[user]["arsip"]:
            st.info("Belum ada arsip")
        else:
            for t in data[user]["arsip"]:
                st.markdown(
                    f"""
                    <div class="transfer-card">
                        <b>📅 Tanggal:</b> {t['tanggal']}<br>
                        <b>💰 Total:</b> Rp {t['awal']:,}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                for p in t["pengeluaran"]:
                    st.write(f"- {p['ket']} | Rp {p['jumlah']:,}")

    # ---------- GANTI PASSWORD ----------
    elif menu == "Ganti Password":
        st.subheader("🔐 Ganti Password")

        old_pass = st.text_input("Password Lama", type="password")
        new_pass = st.text_input("Password Baru", type="password")
        confirm_pass = st.text_input("Ulangi Password Baru", type="password")

        if st.button("Simpan Password"):
            users = load_users()

            if users[user] != old_pass:
                st.error("Password lama salah")
            elif new_pass == "":
                st.warning("Password baru tidak boleh kosong")
            elif new_pass != confirm_pass:
                st.error("Password baru tidak sama")
            else:
                users[user] = new_pass
                save_users(users)
                st.success("Password berhasil diganti")

    # ---------- LOGOUT ----------
    elif menu == "Logout":
        st.session_state.clear()
        st.rerun()
