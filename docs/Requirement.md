# Software Requirements Specification (SRS)
## Dự án: AI Local Source Code Inspector System

### 1. Tổng quan dự án (Project Overview)
Mục tiêu là xây dựng một hệ thống chatbot AI chạy nội bộ (Local AI) có khả năng đọc, hiểu và phân tích các dự án mã nguồn lớn bao gồm cả Frontend, Backend và Cơ sở dữ liệu[cite: 1]. Hệ thống này giúp lập trình viên tra cứu logic, giải thích code và kiểm tra sự đồng bộ giữa các thành phần dự án mà không cần gửi dữ liệu ra ngoài Internet[cite: 1].

---

### 2. Lộ trình phát triển (Roadmap)

#### Giai đoạn 1: AI Context Understanding (Làm AI hiểu ngữ cảnh)
Trọng tâm là xây dựng "bộ não" và khả năng truy xuất dữ liệu từ mã nguồn.

*   **Chỉ mục hóa mã nguồn (Indexing):**
    *   Sử dụng **LlamaIndex** hoặc **LangChain** để quét và chỉ mục hóa toàn bộ mã nguồn[cite: 1].
    *   Thực hiện **Chunking**: Chia nhỏ mã nguồn theo cấu trúc hàm/lớp thay vì dòng văn bản thuần túy[cite: 1]. Mã nguồn có thể gồm **nhiều ngôn ngữ** (VB.NET, C#, Java, Kotlin, TypeScript/JavaScript, SQL, v.v.); chunking phải **định tuyến theo loại file** và có fallback khi không parse AST được[cite: 1].
    *   **Embedding**: Chuyển đổi mã nguồn thành vector thông qua các model như `nomic-embed-text` chạy trên **Ollama**[cite: 1].
    *   **Vector Database**: Lưu trữ chỉ mục vào các DB cục bộ như **ChromaDB**, **Qdrant** hoặc **FAISS**[cite: 1].
*   **Phân tích ngữ cảnh (Contextual Analysis):**
    *   Tích hợp giao thức **Model Context Protocol (MCP)** để AI có khả năng truy cập trực tiếp vào hệ thống file và tài nguyên hệ thống[cite: 1].
    *   AI phải hiểu được mối quan hệ giữa các thành phần, ví dụ: liên kết giữa API Backend và các Component tương ứng ở Frontend[cite: 1].
*   **Xử lý nhiễu:** Thiết lập bộ lọc tự động loại bỏ các thư mục không cần thiết như `node_modules`, `bin`, `obj`, và `.git` khỏi quá trình index[cite: 1].

#### Giai đoạn 2: Interface & AI Skills (Giao diện & Kỹ năng mở rộng)
Trọng tâm là xây dựng môi trường tương tác và các kỹ năng xử lý chuyên sâu.

*   **Giao diện Chat (Input/Output):**
    *   Phát triển giao diện Web bằng **Vue.js** hoặc **React**[cite: 1].
    *   **Input**: Khung chat hỗ trợ ngôn ngữ tự nhiên, cho phép người dùng đặt câu hỏi trực tiếp về source code[cite: 1].
    *   **Output**: Phản hồi thông minh bao gồm giải thích logic, chỉ ra vị trí file cụ thể và định dạng mã nguồn (Syntax Highlighting)[cite: 1].
*   **Hệ thống kỹ năng (AI Skills):**
    *   **Giải thích mã nguồn**: Tóm tắt chức năng của module hoặc file code được yêu cầu[cite: 1].
    *   **Kiểm tra tính đồng bộ**: Phát hiện sự sai lệch giữa các thành phần (ví dụ: dữ liệu giữa các Site trong CSDL phân tán)[cite: 1].
    *   **Hỗ trợ Debug**: Đề xuất sửa lỗi hoặc cải thiện logic dựa trên ngữ cảnh toàn dự án[cite: 1].
*   **Khả năng mở rộng (Scalability):** MCP Server phải cho phép bổ sung thêm các công cụ mới như chạy Unit Test hoặc kiểm tra trạng thái SQL Server[cite: 1].

---

### 3. Yêu cầu kỹ thuật (Technical Stack)

| Thành phần | Công nghệ yêu cầu |
| :--- | :--- |
| **LLM Engine** | Ollama (Qwen2.5-Coder, DeepSeek-Coder)[cite: 1] |
| **Framework AI** | LlamaIndex / LangChain[cite: 1] |
| **Giao thức** | Model Context Protocol (MCP)[cite: 1] |
| **Cơ sở dữ liệu Vector** | ChromaDB / Qdrant / FAISS (Local)[cite: 1] |
| **Backend & Indexing** | Python (FastAPI / FastMCP)[cite: 1] |
| **Frontend UI** | Vue.js / React[cite: 1] |

---

### 4. Quy tắc bảo mật và hiệu năng
*   **Bảo mật**: Toàn bộ quy trình xử lý dữ liệu phải diễn ra Offline (Local), tuyệt đối không gửi dữ liệu ra Internet[cite: 1].
*   **Tính chính xác**: AI phải dẫn chứng được nguồn file/dòng code khi đưa ra phản hồi phân tích[cite: 1].