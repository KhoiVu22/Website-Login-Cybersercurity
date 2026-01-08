import socket
import threading
import os

# Import module xử lý logic (Chúng ta sẽ viết router ở Bước 2, giờ tạm thời để hàm giả)
# from router import handle_request (Tạm comment chờ bước sau)

HOST = '127.0.0.1'
PORT = 8080

def handle_client(conn, addr):
    """
    Hàm này chạy trên một THREAD RIÊNG BIỆT.
    Nhiệm vụ: Nhận request -> Xử lý -> Gửi response -> Đóng kết nối.
    """
    print(f"[NEW THREAD] Đang xử lý kết nối từ: {addr}")
    
    try:
        # 1. Nhận dữ liệu (Raw HTTP Request)
        # buffer size 1024 bytes
        request_data = conn.recv(1024).decode('utf-8')
        
        if not request_data:
            return # Client ngắt kết nối

        # In ra để bạn thấy HTTP Header trông như thế nào
        print(f"--- Raw Request từ {addr} ---\n{request_data}\n---------------------------")

        # 2. Xử lý (Logic này bước sau sẽ chuyển sang Router)
        # Tạm thời server chỉ trả về một câu chào đơn giản
        http_response = """HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8

<html>
    <body>
        <h1>Server tự viết hoạt động tốt!</h1>
        <p>Kết nối của bạn đang được xử lý bởi Thread riêng.</p>
    </body>
</html>
"""
        # 3. Gửi phản hồi
        conn.sendall(http_response.encode('utf-8'))
        
    except Exception as e:
        print(f"[ERROR] Lỗi xử lý client {addr}: {e}")
    finally:
        # 4. Đóng kết nối (Quan trọng: Không đóng sẽ bị leak resource)
        conn.close()
        print(f"[CLOSE] Đã đóng kết nối {addr}")

def start_server():
    """Hàm khởi động Server chính"""
    # Tạo socket TCP (IPv4, Stream)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Cho phép dùng lại port ngay lập tức sau khi tắt server (tránh lỗi Address in use)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen(5) # Hàng đợi tối đa 5 kết nối chờ
        print(f"Server đang chạy tại http://{HOST}:{PORT}")
        print("Đang lắng nghe kết nối...")

        while True:
            # 1. Chấp nhận kết nối (Blocking call - Server dừng ở đây đợi khách)
            conn, addr = server_socket.accept()
            
            # 2. Tạo Thread mới để xử lý khách này
            # target: hàm sẽ chạy, args: tham số truyền vào hàm đó
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
            
            # In số lượng thread đang chạy (để kiểm chứng multi-thread)
            print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")

    except KeyboardInterrupt:
        print("\nĐang tắt server...")
    finally:
        server_socket.close()

if __name__ == "__main__":
    # Đảm bảo thư mục DB tồn tại
    if not os.path.exists('../DB'):
        os.makedirs('../DB')
        
    start_server()