/**
 * Cafe Platform - Admin Panel JavaScript
 * Handles all admin panel functionality
 */

// Admin Panel Class
class AdminPanel {
    constructor() {
        this.currentSection = 'dashboard';
        this.currentCafe = null;
        this.charts = {};
        this.init();
    }

    async init() {
        await this.checkAuth();
        this.bindEvents();
        this.loadDashboard();
    }

    async checkAuth() {
        if (!window.CafePlatform.API.isAuthenticated()) {
            window.location.href = '/login/';
            return;
        }

        const user = window.CafePlatform.API.getCurrentUser();
        if (!user || !user.is_cafe_admin) {
            window.location.href = '/';
            return;
        }

        this.currentCafe = user.cafe;
        document.getElementById('user-name').textContent = user.first_name + ' ' + user.last_name;
    }

    bindEvents() {
        // Sidebar navigation
        document.querySelectorAll('.sidebar-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = e.currentTarget.dataset.section;
                this.switchSection(section);
            });
        });

        // Form submissions
        document.addEventListener('formSuccess', (e) => {
            const form = e.detail.form;
            if (form.id === 'cafe-settings-form') {
                window.CafePlatform.Utils.showNotification('تنظیمات کافه ذخیره شد', 'success');
            }
        });
    }

    switchSection(sectionName) {
        // Update active link
        document.querySelectorAll('.sidebar-link').forEach(link => {
            link.classList.remove('active');
        });
        document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');

        // Hide all sections
        document.querySelectorAll('.admin-section').forEach(section => {
            section.classList.remove('active');
        });

        // Show selected section
        document.getElementById(`${sectionName}-section`).classList.add('active');

        this.currentSection = sectionName;

        // Load section data
        switch (sectionName) {
            case 'dashboard':
                this.loadDashboard();
                break;
            case 'reservations':
                this.loadReservations();
                break;
            case 'menu':
                this.loadMenu();
                break;
            case 'tables':
                this.loadTables();
                break;
            case 'branding':
                this.loadBranding();
                break;
            case 'analytics':
                this.loadAnalytics();
                break;
            case 'settings':
                this.loadSettings();
                break;
        }
    }

    async loadDashboard() {
        try {
            const response = await window.CafePlatform.API.get(`/cafes/admin/cafes/${this.currentCafe}/dashboard_stats/`);
            if (response.ok) {
                const data = await response.json();
                this.updateDashboardStats(data);
            }

            // Load chart data
            const chartResponse = await window.CafePlatform.API.get(`/cafes/admin/cafes/${this.currentCafe}/reservations_chart/`);
            if (chartResponse.ok) {
                const chartData = await chartResponse.json();
                this.renderReservationsChart(chartData);
            }
        } catch (error) {
            console.error('Failed to load dashboard:', error);
        }
    }

    updateDashboardStats(data) {
        document.getElementById('total-reservations').textContent = data.reservations.total;
        document.getElementById('confirmed-reservations').textContent = data.reservations.confirmed;
        document.getElementById('total-revenue').textContent = `$${data.revenue.total}`;
        document.getElementById('table-utilization').textContent = `${data.tables.utilization_today}%`;
    }

    renderReservationsChart(data) {
        const ctx = document.getElementById('reservations-chart').getContext('2d');

        if (this.charts.reservations) {
            this.charts.reservations.destroy();
        }

        this.charts.reservations = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.daily_reservations.map(d => new Date(d.date).toLocaleDateString('fa-IR')),
                datasets: [{
                    label: 'کل رزروها',
                    data: data.daily_reservations.map(d => d.total),
                    borderColor: 'var(--primary-color)',
                    backgroundColor: 'rgba(139, 69, 19, 0.1)',
                    tension: 0.4
                }, {
                    label: 'تایید شده',
                    data: data.daily_reservations.map(d => d.confirmed),
                    borderColor: 'var(--success-color)',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    async loadReservations() {
        const date = document.getElementById('reservations-date').value || new Date().toISOString().split('T')[0];
        const status = document.getElementById('status-filter').value;

        try {
            let url = `/reservations/reservations/?cafe=${this.currentCafe}&reservation_date=${date}`;
            if (status) {
                url += `&status=${status}`;
            }

            const response = await window.CafePlatform.API.get(url);
            if (response.ok) {
                const data = await response.json();
                this.renderReservationsList(data.results || data);
            }
        } catch (error) {
            console.error('Failed to load reservations:', error);
        }
    }

    renderReservationsList(reservations) {
        const container = document.getElementById('reservations-list');

        if (!reservations.length) {
            container.innerHTML = '<div class="empty-state">هیچ رزروی یافت نشد</div>';
            return;
        }

        const html = `
            <table class="data-table">
                <thead>
                    <tr>
                        <th>مشتری</th>
                        <th>میز</th>
                        <th>تاریخ</th>
                        <th>زمان</th>
                        <th>وضعیت</th>
                        <th>اقدامات</th>
                    </tr>
                </thead>
                <tbody>
                    ${reservations.map(reservation => `
                        <tr>
                            <td>${reservation.customer_name}</td>
                            <td>${reservation.table_info}</td>
                            <td>${window.CafePlatform.Utils.formatDate(reservation.reservation_date)}</td>
                            <td>${window.CafePlatform.Utils.formatTime(reservation.reservation_time)}</td>
                            <td>
                                <span class="status-badge status-${reservation.status.toLowerCase()}">
                                    ${this.getStatusText(reservation.status)}
                                </span>
                            </td>
                            <td>
                                <div class="action-buttons">
                                    ${reservation.status === 'PENDING' ? `
                                        <button class="btn btn-sm btn-success" onclick="confirmReservation(${reservation.id})">
                                            تایید
                                        </button>
                                    ` : ''}
                                    <button class="btn btn-sm btn-primary" onclick="viewReservation(${reservation.id})">
                                        مشاهده
                                    </button>
                                    ${reservation.can_cancel ? `
                                        <button class="btn btn-sm btn-danger" onclick="cancelReservation(${reservation.id})">
                                            لغو
                                        </button>
                                    ` : ''}
                                </div>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;

        container.innerHTML = html;
    }

    async loadMenu() {
        try {
            // Load categories
            const categoriesResponse = await window.CafePlatform.API.get(`/menu/categories/?cafe=${this.currentCafe}`);
            if (categoriesResponse.ok) {
                const categories = await categoriesResponse.json();
                this.renderCategories(categories.results || categories);
            }

            // Load menu items
            const itemsResponse = await window.CafePlatform.API.get(`/menu/items/?cafe=${this.currentCafe}`);
            if (itemsResponse.ok) {
                const items = await itemsResponse.json();
                this.renderMenuItems(items.results || items);
            }
        } catch (error) {
            console.error('Failed to load menu:', error);
        }
    }

    renderCategories(categories) {
        const container = document.getElementById('categories-list');

        const html = categories.map(category => `
            <div class="category-item" data-id="${category.id}">
                <div class="category-info">
                    <h4>${category.name}</h4>
                    <p>${category.description || 'بدون توضیحات'}</p>
                    <span class="item-count">${category.item_count} آیتم</span>
                </div>
                <div class="category-actions">
                    <button class="btn btn-sm btn-outline" onclick="editCategory(${category.id})">
                        ویرایش
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteCategory(${category.id})">
                        حذف
                    </button>
                </div>
            </div>
        `).join('');

        container.innerHTML = html || '<div class="empty-state">هیچ دسته‌ای یافت نشد</div>';
    }

    renderMenuItems(items) {
        const container = document.getElementById('menu-items-list');

        const html = items.map(item => `
            <div class="menu-item-card" data-id="${item.id}">
                <div class="item-image">
                    ${item.image ? `<img src="${item.image}" alt="${item.name}">` : '<div class="no-image">بدون تصویر</div>'}
                </div>
                <div class="item-info">
                    <h4>${item.name}</h4>
                    <p>${item.description || 'بدون توضیحات'}</p>
                    <div class="item-meta">
                        <span class="price">$${item.price}</span>
                        <span class="category">${item.category_name}</span>
                        <span class="stock ${item.is_in_stock ? 'in-stock' : 'out-of-stock'}">
                            ${item.is_in_stock ? 'موجود' : 'ناموجود'}
                        </span>
                    </div>
                </div>
                <div class="item-actions">
                    <button class="btn btn-sm btn-outline" onclick="editMenuItem(${item.id})">
                        ویرایش
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteMenuItem(${item.id})">
                        حذف
                    </button>
                </div>
            </div>
        `).join('');

        container.innerHTML = html || '<div class="empty-state">هیچ آیتمی یافت نشد</div>';
    }

    async loadTables() {
        try {
            const response = await window.CafePlatform.API.get(`/cafes/tables/?cafe=${this.currentCafe}`);
            if (response.ok) {
                const data = await response.json();
                this.renderTables(data.results || data);
            }
        } catch (error) {
            console.error('Failed to load tables:', error);
        }
    }

    renderTables(tables) {
        const container = document.getElementById('tables-grid');

        const html = tables.map(table => `
            <div class="table-card ${table.status.toLowerCase()}" data-id="${table.id}">
                <div class="table-header">
                    <h3>${table.table_number}</h3>
                    <span class="table-capacity">${table.capacity} نفره</span>
                </div>
                <div class="table-info">
                    <div class="table-features">
                        ${table.is_window_seat ? '<span class="feature">🪟 کنار پنجره</span>' : ''}
                        ${table.is_outdoor ? '<span class="feature">🌳 فضای باز</span>' : ''}
                        ${table.has_power_outlet ? '<span class="feature">🔌 پریز برق</span>' : ''}
                    </div>
                    <div class="table-section">${table.section || 'سالن اصلی'}</div>
                    <div class="table-status status-${table.status.toLowerCase()}">
                        ${this.getTableStatusText(table.status)}
                    </div>
                </div>
                <div class="table-actions">
                    <button class="btn btn-sm btn-outline" onclick="editTable(${table.id})">
                        ویرایش
                    </button>
                    <button class="btn btn-sm ${table.is_active ? 'btn-warning' : 'btn-success'}"
                            onclick="toggleTable(${table.id}, ${!table.is_active})">
                        ${table.is_active ? 'غیرفعال' : 'فعال'}
                    </button>
                </div>
            </div>
        `).join('');

        container.innerHTML = html || '<div class="empty-state">هیچ میزی یافت نشد</div>';
    }

    async loadBranding() {
        try {
            const response = await window.CafePlatform.API.get(`/branding/themes/?cafe=${this.currentCafe}`);
            if (response.ok) {
                const data = await response.json();
                const themes = data.results || data;
                const activeTheme = themes.find(theme => theme.is_active) || themes[0];

                if (activeTheme) {
                    this.renderThemeSettings(activeTheme);
                }
            }
        } catch (error) {
            console.error('Failed to load branding:', error);
        }
    }

    renderThemeSettings(theme) {
        const container = document.getElementById('theme-settings');

        const html = `
            <form id="theme-form" data-component="form" data-action="/api/v1/branding/themes/${theme.id}/" data-method="PATCH">
                <div class="theme-colors">
                    <h4>رنگ‌ها</h4>
                    <div class="color-grid">
                        <div class="form-group">
                            <label class="form-label">رنگ اصلی</label>
                            <input type="color" name="primary_color" value="${theme.primary_color}" class="form-control">
                        </div>
                        <div class="form-group">
                            <label class="form-label">رنگ ثانویه</label>
                            <input type="color" name="secondary_color" value="${theme.secondary_color}" class="form-control">
                        </div>
                        <div class="form-group">
                            <label class="form-label">رنگ اکسنت</label>
                            <input type="color" name="accent_color" value="${theme.accent_color}" class="form-control">
                        </div>
                        <div class="form-group">
                            <label class="form-label">رنگ موفقیت</label>
                            <input type="color" name="success_color" value="${theme.success_color}" class="form-control">
                        </div>
                    </div>
                </div>

                <div class="theme-typography">
                    <h4>تایپوگرافی</h4>
                    <div class="form-group">
                        <label class="form-label">فونت اصلی</label>
                        <select name="font_family_primary" class="form-control">
                            <option value="Vazir, sans-serif" ${theme.font_family_primary.includes('Vazir') ? 'selected' : ''}>وزیر</option>
                            <option value="Inter, sans-serif" ${theme.font_family_primary.includes('Inter') ? 'selected' : ''}>اینتر</option>
                            <option value="Arial, sans-serif" ${theme.font_family_primary.includes('Arial') ? 'selected' : ''}>آریال</option>
                        </select>
                    </div>
                </div>

                <button type="submit" class="btn btn-primary">ذخیره تغییرات</button>
            </form>
        `;

        container.innerHTML = html;

        // Initialize form component
        const formElement = document.getElementById('theme-form');
        if (formElement) {
            new window.CafePlatform.Form(formElement, {
                onSubmit: async (data) => {
                    const response = await window.CafePlatform.API.patch(`/branding/themes/${theme.id}/`, data);
                    if (response.ok) {
                        const updatedTheme = await response.json();
                        window.CafePlatform.ThemeManager.applyTheme(updatedTheme);
                        window.CafePlatform.Utils.showNotification('تم بروزرسانی شد', 'success');
                    }
                    return response;
                }
            });
        }
    }

    async loadAnalytics() {
        const period = document.getElementById('analytics-period').value;

        try {
            const response = await window.CafePlatform.API.get(`/cafes/${this.currentCafe}/analytics/?period=${period}`);
            if (response.ok) {
                const data = await response.json();
                this.renderAnalytics(data);
            }
        } catch (error) {
            console.error('Failed to load analytics:', error);
        }
    }

    renderAnalytics(data) {
        // Revenue analytics
        document.getElementById('analytics-revenue').innerHTML = `
            <div class="metric">
                <span class="metric-value">$${data.revenue.total_revenue}</span>
                <span class="metric-label">کل درآمد</span>
            </div>
            <div class="metric">
                <span class="metric-value">$${data.revenue.avg_reservation_value}</span>
                <span class="metric-label">میانگین رزرو</span>
            </div>
        `;

        // Customer analytics
        document.getElementById('analytics-customers').innerHTML = `
            <div class="metric">
                <span class="metric-value">${data.customers.unique_customers}</span>
                <span class="metric-label">کل مشتریان</span>
            </div>
            <div class="metric">
                <span class="metric-value">${data.customers.returning_customers}</span>
                <span class="metric-label">مشتریان وفادار</span>
            </div>
        `;

        // Menu performance
        const menuHtml = data.menu_performance.map(item => `
            <div class="menu-performance-item">
                <span class="capacity">${item.capacity} نفره</span>
                <span class="count">${item.count} رزرو</span>
            </div>
        `).join('');

        document.getElementById('analytics-menu').innerHTML = menuHtml || '<div class="empty-state">داده‌ای یافت نشد</div>';
    }

    async loadSettings() {
        try {
            const response = await window.CafePlatform.API.get(`/cafes/cafes/${this.currentCafe}/`);
            if (response.ok) {
                const cafe = await response.json();
                this.populateSettingsForm(cafe);
            }
        } catch (error) {
            console.error('Failed to load settings:', error);
        }
    }

    populateSettingsForm(cafe) {
        document.getElementById('cafe-name').value = cafe.name || '';
        document.getElementById('cafe-description').value = cafe.description || '';
        document.getElementById('cafe-address').value = cafe.address || '';
        document.getElementById('cafe-phone').value = cafe.phone_number || '';
    }

    getStatusText(status) {
        const statusMap = {
            'PENDING': 'در انتظار',
            'CONFIRMED': 'تایید شده',
            'CANCELLED': 'لغو شده',
            'COMPLETED': 'تکمیل شده',
            'NO_SHOW': 'ناپدید'
        };
        return statusMap[status] || status;
    }

    getTableStatusText(status) {
        const statusMap = {
            'AVAILABLE': 'موجود',
            'RESERVED': 'رزرو شده',
            'OCCUPIED': 'اشغال',
            'MAINTENANCE': 'در تعمیر'
        };
        return statusMap[status] || status;
    }
}

// Global functions for button actions
function logout() {
    window.CafePlatform.API.logout();
}

function refreshDashboard() {
    if (window.adminPanel) {
        window.adminPanel.loadDashboard();
    }
}

function confirmReservation(id) {
    // Implementation for confirming reservation
    console.log('Confirm reservation:', id);
}

function cancelReservation(id) {
    // Implementation for cancelling reservation
    console.log('Cancel reservation:', id);
}

function viewReservation(id) {
    // Implementation for viewing reservation details
    console.log('View reservation:', id);
}

function showAddCategoryModal() {
    // Implementation for showing add category modal
    console.log('Show add category modal');
}

function showAddMenuItemModal() {
    // Implementation for showing add menu item modal
    console.log('Show add menu item modal');
}

function showAddTableModal() {
    // Implementation for showing add table modal
    console.log('Show add table modal');
}

function showBrandingModal() {
    // Implementation for showing branding modal
    console.log('Show branding modal');
}

function loadAnalytics() {
    if (window.adminPanel) {
        window.adminPanel.loadAnalytics();
    }
}

function loadReservations() {
    if (window.adminPanel) {
        window.adminPanel.loadReservations();
    }
}

function loadTableAvailability() {
    if (window.adminPanel) {
        // Implementation for loading table availability
        console.log('Load table availability');
    }
}

// Initialize admin panel when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.adminPanel = new AdminPanel();
});