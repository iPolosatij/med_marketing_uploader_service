class Dashboard {
    constructor() {
        this.token = localStorage.getItem('token');
        this.currentUser = null;
        this.init();
    }

    async init() {
        if (!this.token) {
            window.location.href = '/login';
            return;
        }

        await this.loadUserInfo();
        this.setupEventListeners();
        this.loadFiles();
        this.loadUsers();
    }

    async loadUserInfo() {
        try {
            const response = await fetch('/api/users/me', {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (response.ok) {
                this.currentUser = await response.json();
                this.updateUI();
            } else {
                this.logout();
            }
        } catch (error) {
            console.error('Error loading user info:', error);
            this.logout();
        }
    }

    updateUI() {
        const usernameElement = document.getElementById('username');
        if (usernameElement && this.currentUser) {
            usernameElement.textContent = this.currentUser.username;
        }

        const adminTabs = document.querySelectorAll('.admin-only');
        if (this.currentUser && this.currentUser.is_admin === 1) {
            adminTabs.forEach(tab => tab.style.display = 'block');
        } else {
            adminTabs.forEach(tab => tab.style.display = 'none');
        }
    }

    setupEventListeners() {
        // Вкладки
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => this.switchTab(tab.dataset.tab));
        });

        // Форма загрузки PDF
        document.getElementById('pdfForm')?.addEventListener('submit', (e) => this.uploadFile(e, 'pdf'));
        
        // Форма загрузки изображения
        document.getElementById('imageForm')?.addEventListener('submit', (e) => this.uploadFile(e, 'image'));

        // Форма создания пользователя
        document.getElementById('createUserForm')?.addEventListener('submit', (e) => this.createUser(e));

        // Кнопка выхода
        document.getElementById('logoutBtn')?.addEventListener('click', () => this.logout());

        // Предпросмотр файлов
        document.getElementById('pdfFile')?.addEventListener('change', (e) => this.previewFile(e, 'pdf'));
        document.getElementById('imageFile')?.addEventListener('change', (e) => this.previewFile(e, 'image'));
    }

    switchTab(tabName) {
        // Обновляем активные вкладки
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.tab === tabName);
        });

        // Показываем активный контент
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.toggle('active', content.id === `${tabName}Tab`);
        });
    }

    async uploadFile(event, fileType) {
        event.preventDefault();
        
        const form = event.target;
        const formData = new FormData(form);
        const submitBtn = form.querySelector('.btn');
        const originalText = submitBtn.textContent;

        try {
            submitBtn.textContent = 'Загрузка...';
            submitBtn.disabled = true;

            const response = await fetch(`/api/files/upload/${fileType}`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.token}`
                },
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.showAlert('Файл успешно загружен!', 'success');
                form.reset();
                this.loadFiles();
            } else {
                this.showAlert(result.detail || 'Ошибка загрузки', 'error');
            }
        } catch (error) {
            console.error('Upload error:', error);
            this.showAlert('Ошибка загрузки', 'error');
        } finally {
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        }
    }

    async createUser(event) {
        event.preventDefault();
        
        const form = event.target;
        const formData = new FormData(form);
        const data = {
            username: formData.get('username'),
            password: formData.get('password')
        };

        try {
            const response = await fetch('/api/admin/users', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                this.showAlert('Пользователь успешно создан!', 'success');
                form.reset();
                this.loadUsers();
            } else {
                this.showAlert(result.detail || 'Ошибка создания пользователя', 'error');
            }
        } catch (error) {
            console.error('Create user error:', error);
            this.showAlert('Ошибка создания пользователя', 'error');
        }
    }

    async deleteUser(userId) {
        if (!confirm('Вы уверены, что хотите удалить этого пользователя?')) {
            return;
        }

        try {
            const response = await fetch(`/api/admin/users/${userId}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (response.ok) {
                this.showAlert('Пользователь удален!', 'success');
                this.loadUsers();
            } else {
                const result = await response.json();
                this.showAlert(result.detail || 'Ошибка удаления', 'error');
            }
        } catch (error) {
            console.error('Delete user error:', error);
            this.showAlert('Ошибка удаления пользователя', 'error');
        }
    }

    async loadFiles() {
        try {
            const response = await fetch('/api/files/my-files', {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (response.ok) {
                const files = await response.json();
                this.renderFiles(files);
            }
        } catch (error) {
            console.error('Error loading files:', error);
        }
    }

    async loadUsers() {
        if (this.currentUser?.is_admin !== 1) return;

        try {
            const response = await fetch('/api/admin/users', {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (response.ok) {
                const users = await response.json();
                this.renderUsers(users);
            }
        } catch (error) {
            console.error('Error loading users:', error);
        }
    }

    renderFiles(files) {
        const container = document.getElementById('filesList');
        if (!container) return;

        if (files.length === 0) {
            container.innerHTML = '<div class="alert">Файлы не загружены</div>';
            return;
        }

        container.innerHTML = files.map(file => `
            <div class="file-item">
                <div>
                    <div class="file-name">Ключ: ${file.key_word}</div>
                    <div class="file-type">${file.file_type === 'pdf' ? 'PDF документ' : 'Изображение'}</div>
                </div>
                <div>
                    <small>${new Date(file.uploaded_at).toLocaleDateString()}</small>
                </div>
            </div>
        `).join('');
    }

    renderUsers(users) {
        const container = document.getElementById('usersList');
        if (!container) return;

        container.innerHTML = users.map(user => `
            <tr>
                <td>${user.username}</td>
                <td>${user.is_admin === 1 ? 'Админ' : 'Пользователь'}</td>
                <td>${new Date(user.created_at).toLocaleDateString()}</td>
                <td>
                    ${user.id !== this.currentUser?.id ? 
                        `<button onclick="dashboard.deleteUser(${user.id})" class="delete-btn">Удалить</button>` : 
                        '<small>(текущий)</small>'}
                </td>
            </tr>
        `).join('');
    }

    previewFile(event, fileType) {
        const file = event.target.files[0];
        const previewId = fileType === 'pdf' ? 'pdfPreview' : 'imagePreview';
        const previewElement = document.getElementById(previewId);
        
        if (previewElement) {
            if (file) {
                previewElement.textContent = `Файл: ${file.name} (${(file.size / 1024).toFixed(2)} KB)`;
            } else {
                previewElement.textContent = '';
            }
        }
    }

    showAlert(message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;

        const container = document.querySelector('.content');
        container.insertBefore(alertDiv, container.firstChild);

        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    logout() {
        localStorage.removeItem('token');
        window.location.href = '/login';
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new Dashboard();
});