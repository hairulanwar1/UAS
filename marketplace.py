from datetime import date
from typing import Dict, List, Optional
from products import ProductCatalog, Product
from users import UserManager, User, Voucher
from orders import OrderManager, OrderItem


class Marketplace:
    def __init__(self) -> None:
        self.user_manager = UserManager()
        self.catalog = ProductCatalog()
        self.orders = OrderManager()
        self.catalog.sample_catalog()

    def show_main_menu(self) -> None:
        print("\n=== UAS Marketplace ===")
        print("1. Login / Daftar (Admin / Customer)")
        print("2. Lihat Produk")
        print("3. Keluar")

    def show_customer_menu(self, user: User) -> None:
        print(f"\n=== Halo, {user.username}! (Customer) ===")
        print("1. Lihat Produk")
        print("2. Belanja Produk")
        print("3. Lihat Voucher Aktif")
        print("4. Klaim Diskon dengan Poin")
        print("5. Rating Produk")
        print("6. Tukar Poin dengan Voucher dan Diskon")
        print("7. Lihat Pesanan")
        print("8. Logout")

    def show_admin_menu(self, user: User) -> None:
        print(f"\n=== Halo, {user.username}! (Admin) ===")
        print("1. Lihat Produk")
        print("2. Tambah Produk")
        print("3. Hapus Produk")
        print("4. Lihat Semua Pesanan")
        print("5. Ubah Status Pesanan")
        print("6. Logout")

    def list_products(self) -> None:
        print("\nDaftar Produk:")
        for product in self.catalog.list_products():
            print(
                f"{product.id}. {product.name} - Rp{product.price:,} - Stok {product.stock} - Rating {product.average_rating():.1f}"
            )

    def select_login_role(self) -> str:
        while True:
            print("\nLogin sebagai:")
            print("1. Admin")
            print("2. Customer")
            choice = input("Pilih peran: ").strip()
            if choice == "1":
                return "admin"
            if choice == "2":
                return "customer"
            print("Pilihan tidak valid. Masukkan 1 untuk Admin atau 2 untuk Customer.")

    def login_user(self) -> Optional[User]:
        role = self.select_login_role()
        if role == "admin":
            admin_num = input("Masukkan nomor admin (1/2/3): ").strip()
            admin_map = {"1": ("admin1", "123"), "2": ("admin2", "456"), "3": ("admin3", "789")}
            if admin_num not in admin_map:
                print("Nomor admin tidak valid.")
                return None
            username, correct_password = admin_map[admin_num]
            password = input("Masukkan password: ").strip()
            if password != correct_password:
                print("Password admin salah.")
                return None
            user = self.user_manager.login(username, role="admin")
        else:
            username = input("Masukkan nama pengguna: ").strip()
            if not username:
                print("Nama pengguna tidak boleh kosong.")
                return self.login_user()
            if username.isdigit():
                print("Nama pengguna tidak boleh hanya angka.")
                return self.login_user()
            user = self.user_manager.login(username)
        
        reward_message = self.user_manager.process_daily_login(user)
        if reward_message:
            print(reward_message)
        else:
            print("Anda sudah login hari ini. Tidak ada reward ulang.")
        return user

    def add_product(self) -> None:
        name = input("Nama produk: ").strip()
        if not name:
            print("Nama produk tidak boleh kosong.")
            return
        price_text = input("Harga produk: ").strip()
        stock_text = input("Stok produk: ").strip()
        if not price_text.isdigit() or not stock_text.isdigit():
            print("Harga dan stok harus angka.")
            return
        product_id = len(self.catalog.products) + 1
        self.catalog.add_product(
            Product(id=product_id, name=name, price=int(price_text), stock=int(stock_text))
        )
        print(f"Produk {name} berhasil ditambahkan.")

    def remove_product(self) -> None:
        self.list_products()
        product_id_text = input("Masukkan ID produk yang ingin dihapus: ").strip()
        if not product_id_text.isdigit():
            print("ID produk tidak valid.")
            return
        product_id = int(product_id_text)
        product = self.catalog.get_product(product_id)
        if not product:
            print("Produk tidak ditemukan.")
            return
        self.catalog.products = [p for p in self.catalog.products if p.id != product_id]
        print(f"Produk {product.name} berhasil dihapus.")

    def buy_products(self, user: User) -> None:
        self.list_products()
        cart_items: List[OrderItem] = []
        while True:
            product_id = input("Masukkan ID produk yang ingin dibeli (atau 'selesai'): ").strip()
            if product_id.lower() == "selesai":
                break
            if not product_id.isdigit():
                print("Masukkan ID produk yang valid.")
                continue
            product = self.catalog.get_product(int(product_id))
            if not product:
                print("Produk tidak ditemukan.")
                continue
            quantity_text = input("Masukkan jumlah: ").strip()
            if not quantity_text.isdigit():
                print("Jumlah harus berupa angka.")
                continue
            quantity = int(quantity_text)
            if quantity <= 0 or quantity > product.stock:
                print("Jumlah tidak valid atau melebihi stok.")
                continue
            cart_items.append(OrderItem(product=product, quantity=quantity))
            product.stock -= quantity
            print(f"{quantity} x {product.name} ditambahkan ke keranjang.")

        if not cart_items:
            print("Keranjang kosong.")
            return

        voucher = self.choose_voucher(user)
        order = self.orders.checkout(user, cart_items, voucher)
        print(f"Total bayar: Rp{order.total_price:,}")
        print(f"Diskon diterapkan: Rp{order.discount_applied:,}")
        print(f"Status pesanan: {order.status}")
        print("Pesanan akan tetap Pending sampai admin mengubah status ke Diproses atau Selesai.")
        print(f"Anda mendapat {max(1, order.total_price // 10_000)} poin reward.")

    def choose_voucher(self, user: User) -> Optional[Voucher]:
        vouchers = user.available_vouchers()
        if not vouchers:
            print("Tidak ada voucher aktif.")
            return None
        print("Voucher aktif:")
        for idx, voucher in enumerate(vouchers, 1):
            print(
                f"{idx}. {voucher.code} - {voucher.discount_pct}% - Exp: {voucher.expiration_date} - {voucher.source}"
            )
        choice = input("Pilih voucher untuk digunakan (nomor) atau tekan Enter untuk tidak menggunakan: ").strip()
        if not choice:
            return None
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(vouchers):
            print("Pilihan voucher tidak valid.")
            return None
        return vouchers[int(choice) - 1]

    def show_voucher_menu(self, user: User) -> None:
        print(f"\nPoin Anda: {user.points}")
        vouchers = user.available_vouchers()
        if not vouchers:
            print("Tidak ada voucher aktif saat ini.")
            return
        print("Voucher aktif:")
        for voucher in vouchers:
            print(
                f"- {voucher.code}: {voucher.discount_pct}% - Exp: {voucher.expiration_date} - {voucher.source}"
            )

    def claim_discount_with_points(self, user: User) -> None:
        print(f"\nPoin Anda: {user.points}")
        print("1. Tukar 100 poin -> voucher 10%")
        print("2. Tukar 200 poin -> voucher 20%")
        print("3. Batal")
        choice = input("Pilih opsi: ").strip()
        if choice == "1":
            voucher = user.redeem_points_for_voucher(100, 10)
        elif choice == "2":
            voucher = user.redeem_points_for_voucher(200, 20)
        else:
            print("Batal menukar poin.")
            return
        if voucher:
            print(f"Berhasil! Voucher {voucher.discount_pct}% terklaim: {voucher.code}")
        else:
            print("Poin Anda tidak cukup untuk klaim voucher ini.")

    def rate_product(self, user: User) -> None:
        self.list_products()
        product_id = input("Masukkan ID produk yang ingin dinilai: ").strip()
        if not product_id.isdigit():
            print("ID produk tidak valid.")
            return
        product = self.catalog.get_product(int(product_id))
        if not product:
            print("Produk tidak ditemukan.")
            return
        if product_id in user.product_ratings:
            print("Anda sudah memberi rating untuk produk ini.")
            return
        rating_text = input("Masukkan nilai rating 1-5: ").strip()
        if not rating_text.isdigit():
            print("Rating harus angka.")
            return
        rating = int(rating_text)
        if rating < 1 or rating > 5:
            print("Rating harus antara 1 sampai 5.")
            return
        product.add_rating(rating)
        user.product_ratings[product_id] = rating
        reward_message = self.user_manager.process_rating_reward(user, rating, "Produk")
        print(reward_message)

    def list_user_orders(self, user: User) -> None:
        orders = [order for order in self.orders.list_orders() if order.user.username.lower() == user.username.lower()]
        if not orders:
            print("Anda belum memiliki pesanan.")
            return
        print("\nPesanan Anda:")
        for order in orders:
            print(f"Order #{order.id} - Total: Rp{order.total_price:,} - Status: {order.status}")
            for item in order.items:
                print(f"  - {item.product.name} x{item.quantity}")

    def show_all_orders(self) -> None:
        orders = self.orders.list_orders()
        if not orders:
            print("Belum ada pesanan.")
            return
        print("\nSemua Pesanan:")
        for order in orders:
            print(f"Order #{order.id} - User: {order.user.username} - Total: Rp{order.total_price:,} - Status: {order.status}")
            for item in order.items:
                print(f"  - {item.product.name} x{item.quantity}")

    def change_order_status(self) -> None:
        self.show_all_orders()
        order_id_text = input("Masukkan ID pesanan yang ingin diubah: ").strip()
        if not order_id_text.isdigit():
            print("ID pesanan tidak valid.")
            return
        order_id = int(order_id_text)
        print("Pilih status baru:")
        print("1. Pending")
        print("2. Diproses")
        print("3. Selesai")
        status_choice = input("Pilihan status: ").strip()
        status_map = {"1": "Pending", "2": "Diproses", "3": "Selesai"}
        if status_choice not in status_map:
            print("Pilihan status tidak valid.")
            return
        updated = self.orders.update_order_status(order_id, status_map[status_choice])
        if updated:
            print(f"Status pesanan #{order_id} berhasil diubah menjadi {status_map[status_choice]}.")
        else:
            print("Pesanan tidak ditemukan.")

    def run(self) -> None:
        while True:
            self.show_main_menu()
            choice = input("Pilih menu: ").strip()
            if choice == "1":
                user = self.login_user()
                if user is None:
                    continue
                if user.is_admin:
                    while True:
                        self.show_admin_menu(user)
                        sub_choice = input("Pilih menu: ").strip()
                        if sub_choice == "1":
                            self.list_products()
                        elif sub_choice == "2":
                            self.add_product()
                        elif sub_choice == "3":
                            self.remove_product()
                        elif sub_choice == "4":
                            self.show_all_orders()
                        elif sub_choice == "5":
                            self.change_order_status()
                        elif sub_choice == "6":
                            break
                        else:
                            print("Pilihan tidak valid.")
                else:
                    while True:
                        self.show_customer_menu(user)
                        sub_choice = input("Pilih menu: ").strip()
                        if sub_choice == "1":
                            self.list_products()
                        elif sub_choice == "2":
                            self.buy_products(user)
                        elif sub_choice == "3":
                            self.show_voucher_menu(user)
                        elif sub_choice == "4":
                            self.claim_discount_with_points(user)
                        elif sub_choice == "5":
                            self.rate_product(user)
                        elif sub_choice == "6":
                            self.claim_discount_with_points(user)
                        elif sub_choice == "7":
                            self.list_user_orders(user)
                        elif sub_choice == "8":
                            break
                        else:
                            print("Pilihan tidak valid.")
            elif choice == "2":
                self.list_products()
            elif choice == "3":
                print("Terima kasih telah menggunakan aplikasi.")
                break
            else:
                print("Pilihan tidak valid.")
