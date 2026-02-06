/**
 * Cafe Platform - Customer Panel JavaScript
 * Handles customer-facing functionality
 */

class CustomerPanel {
    constructor(cafeId) {
        this.cafeId = cafeId;
        this.currentSection = 'menu';
        this.cart = this.loadCart();
        this.cafeData = null;
        this.menuItems = [];
        this.selectedCategory = '';
        this.filters = {
            vegetarian: false,
            vegan: false,
            glutenFree: false
        };
        this.init();
    }

    async init() {
        await this.loadCafeData();
        this.bindEvents();
        this.updateCartDisplay();
        this.loadMenu();
    }

    async loadCafeData() {
        try {
            const response = await window.CafePlatform.API.get(`/cafes/cafes/${this.cafeId}/`);
            if (response.ok) {
                this.cafeData = await response.json();
                this.updateCafeInfo();
            }

            // Load theme
            window.CafePlatform.ThemeManager.loadTheme(this.cafeId);

        } catch (error) {
            console.error('Failed to load cafe data:', error);
            window.CafePlatform.Utils.showNotification('خطا در بارگذاری اطلاعات کافه', 'error');
        }
    }

    updateCafeInfo() {
        if (!this.cafeData) return;

        document.getElementById('cafe-name').textContent = this.cafeData.name;
        document.getElementById('cafe-description').textContent = this.cafeData.description || '';
        document.getElementById('cafe-address').textContent = `📍 ${this.cafeData.address}`;
        document.getElementById('cafe-phone').textContent = `📞 ${this.cafeData.phone_number || 'ندارد'}`;
    }

    bindEvents() {
        // Navigation tabs
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.addEventListener('click', (e) => {
                const section = e.currentTarget.dataset.section;
                this.switchSection(section);
            });
        });

        // Menu filters
        document.getElementById('category-filter').addEventListener('change', (e) => {
            this.selectedCategory = e.target.value;
            this.filterMenuItems();
        });

        document.getElementById('vegetarian-filter').addEventListener('change', (e) => {
            this.filters.vegetarian = e.target.checked;
            this.filterMenuItems();
        });

        document.getElementById('vegan-filter').addEventListener('change', (e) => {
            this.filters.vegan = e.target.checked;
            this.filterMenuItems();
        });

        document.getElementById('gluten-free-filter').addEventListener('change', (e) => {
            this.filters.glutenFree = e.target.checked;
            this.filterMenuItems();
        });

        // Cart events
        document.addEventListener('click', (e) => {
            if (e.target.matches('.add-to-cart-btn')) {
                const itemId = parseInt(e.target.dataset.itemId);
                this.addToCart(itemId);
            }

            if (e.target.matches('.quantity-btn')) {
                const itemId = parseInt(e.target.dataset.itemId);
                const action = e.target.dataset.action;
                this.updateCartItemQuantity(itemId, action);
            }

            if (e.target.matches('.remove-item-btn')) {
                const itemId = parseInt(e.target.dataset.itemId);
                this.removeFromCart(itemId);
            }
        });
    }

    switchSection(sectionName) {
        // Update active tab
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');

        // Hide all sections
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });

        // Show selected section
        document.getElementById(`${sectionName}-section`).classList.add('active');

        this.currentSection = sectionName;

        // Load section data
        switch (sectionName) {
            case 'menu':
                this.loadMenu();
                break;
            case 'reservations':
                this.loadUserReservations();
                break;
            case 'info':
                this.loadCafeInfo();
                break;
        }
    }

    async loadMenu() {
        try {
            // Load categories
            const categoriesResponse = await window.CafePlatform.API.get(`/menu/categories/?cafe=${this.cafeId}`);
            if (categoriesResponse.ok) {
                const categoriesData = await categoriesResponse.json();
                this.renderCategories(categoriesData.results || categoriesData);
            }

            // Load menu items
            const itemsResponse = await window.CafePlatform.API.get(`/menu/items/?cafe=${this.cafeId}`);
            if (itemsResponse.ok) {
                const itemsData = await itemsResponse.json();
                this.menuItems = itemsData.results || itemsData;
                this.renderMenuItems(this.menuItems);
            }
        } catch (error) {
            console.error('Failed to load menu:', error);
            window.CafePlatform.Utils.showNotification('خطا در بارگذاری منو', 'error');
        }
    }

    renderCategories(categories) {
        const container = document.getElementById('menu-categories');

        const html = categories.map(category => `
            <div class="category-card" data-category="${category.name}">
                <h3>${category.name}</h3>
                <span class="category-count">${category.item_count} آیتم</span>
            </div>
        `).join('');

        container.innerHTML = html;

        // Bind category click events
        container.querySelectorAll('.category-card').forEach(card => {
            card.addEventListener('click', () => {
                const categoryName = card.dataset.category;
                this.selectCategory(categoryName);
            });
        });

        // Update category filter dropdown
        const filterSelect = document.getElementById('category-filter');
        filterSelect.innerHTML = '<option value="">همه دسته‌ها</option>' +
            categories.map(cat => `<option value="${cat.name}">${cat.name}</option>`).join('');
    }

    selectCategory(categoryName) {
        // Update active category
        document.querySelectorAll('.category-card').forEach(card => {
            card.classList.remove('active');
        });

        if (categoryName) {
            const activeCard = document.querySelector(`[data-category="${categoryName}"]`);
            if (activeCard) {
                activeCard.classList.add('active');
            }
        }

        this.selectedCategory = categoryName;
        document.getElementById('category-filter').value = categoryName;
        this.filterMenuItems();
    }

    filterMenuItems() {
        let filteredItems = [...this.menuItems];

        // Category filter
        if (this.selectedCategory) {
            filteredItems = filteredItems.filter(item => item.category_name === this.selectedCategory);
        }

        // Dietary filters
        if (this.filters.vegetarian) {
            filteredItems = filteredItems.filter(item => item.is_vegetarian);
        }

        if (this.filters.vegan) {
            filteredItems = filteredItems.filter(item => item.is_vegan);
        }

        if (this.filters.glutenFree) {
            filteredItems = filteredItems.filter(item => item.is_gluten_free);
        }

        this.renderMenuItems(filteredItems);
    }

    renderMenuItems(items) {
        const container = document.getElementById('menu-items');

        if (!items.length) {
            container.innerHTML = '<div class="empty-state">هیچ آیتمی یافت نشد</div>';
            return;
        }

        const html = items.map(item => {
            const cartItem = this.cart.items.find(cartItem => cartItem.id === item.id);
            const quantity = cartItem ? cartItem.quantity : 0;

            return `
                <div class="menu-item-card" data-item-id="${item.id}">
                    <div class="item-image">
                        ${item.image ? `<img src="${item.image}" alt="${item.name}">` : '<div class="no-image">بدون تصویر</div>'}
                        ${!item.is_available ? '<div class="item-badge">ناموجود</div>' : ''}
                    </div>
                    <div class="item-info">
                        <h3>${item.name}</h3>
                        <p class="item-description">${item.description || 'بدون توضیحات'}</p>

                        <div class="item-meta">
                            <span class="item-price">$${item.price}</span>
                            ${item.calories ? `<span class="calories">${item.calories} کالری</span>` : ''}
                        </div>

                        <div class="item-features">
                            ${item.is_vegetarian ? '<span class="feature-tag">🌱 گیاهی</span>' : ''}
                            ${item.is_vegan ? '<span class="feature-tag">🌱 وگان</span>' : ''}
                            ${item.is_gluten_free ? '<span class="feature-tag">🌾 بدون گلوتن</span>' : ''}
                        </div>

                        <div class="item-actions">
                            ${quantity > 0 ? `
                                <div class="quantity-controls">
                                    <button class="quantity-btn" data-item-id="${item.id}" data-action="decrease">-</button>
                                    <span class="quantity-display">${quantity}</span>
                                    <button class="quantity-btn" data-item-id="${item.id}" data-action="increase">+</button>
                                </div>
                            ` : `
                                <button class="add-to-cart-btn ${!item.is_available ? 'disabled' : ''}"
                                        data-item-id="${item.id}"
                                        ${!item.is_available ? 'disabled' : ''}>
                                    🛒 افزودن به سبد
                                </button>
                            `}
                        </div>
                    </div>
                </div>
            `;
        }).join('');

        container.innerHTML = html;
    }

    addToCart(itemId) {
        const item = this.menuItems.find(item => item.id === itemId);
        if (!item || !item.is_available) return;

        const existingItem = this.cart.items.find(cartItem => cartItem.id === itemId);

        if (existingItem) {
            existingItem.quantity += 1;
        } else {
            this.cart.items.push({
                id: item.id,
                name: item.name,
                price: parseFloat(item.price),
                quantity: 1,
                image: item.image
            });
        }

        this.saveCart();
        this.updateCartDisplay();

        // Show success animation for add to cart
        const addButton = e.target;
        addButton.classList.add('btn-success-animation');
        setTimeout(() => addButton.classList.remove('btn-success-animation'), 600);

        // Show success notification with animation
        window.CafePlatform.Utils.showSuccessAnimation('آیتم به سبد خرید اضافه شد!');

        // Re-render menu items to show quantity controls
        this.renderMenuItems(this.menuItems);
    }

    updateCartItemQuantity(itemId, action) {
        const cartItem = this.cart.items.find(item => item.id === itemId);
        if (!cartItem) return;

        if (action === 'increase') {
            cartItem.quantity += 1;
        } else if (action === 'decrease') {
            cartItem.quantity -= 1;
            if (cartItem.quantity <= 0) {
                this.removeFromCart(itemId);
                return;
            }
        }

        this.saveCart();
        this.updateCartDisplay();
        this.renderMenuItems(this.menuItems);
    }

    removeFromCart(itemId) {
        this.cart.items = this.cart.items.filter(item => item.id !== itemId);
        this.saveCart();
        this.updateCartDisplay();
        this.renderMenuItems(this.menuItems);
        window.CafePlatform.Utils.showNotification('آیتم از سبد خرید حذف شد');
    }

    updateCartDisplay() {
        const cartCount = document.getElementById('cart-count');
        const cartTotal = document.getElementById('cart-total');
        const cartItems = document.getElementById('cart-items');

        const totalItems = this.cart.items.reduce((sum, item) => sum + item.quantity, 0);
        const totalPrice = this.cart.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);

        cartCount.textContent = totalItems;
        cartTotal.textContent = `$${totalPrice.toFixed(2)}`;

        const html = this.cart.items.map(item => `
            <div class="cart-item">
                <div class="cart-item-image">
                    ${item.image ? `<img src="${item.image}" alt="${item.name}">` : '🍽️'}
                </div>
                <div class="cart-item-info">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">$${item.price.toFixed(2)} × ${item.quantity}</div>
                </div>
                <div class="cart-item-controls">
                    <button class="quantity-btn" data-item-id="${item.id}" data-action="decrease">-</button>
                    <span class="quantity-display">${item.quantity}</span>
                    <button class="quantity-btn" data-item-id="${item.id}" data-action="increase">+</button>
                    <button class="remove-item-btn" data-item-id="${item.id}">🗑️</button>
                </div>
            </div>
        `).join('');

        cartItems.innerHTML = html || '<div class="empty-state">سبد خرید خالی است</div>';
    }

    loadCart() {
        return window.CafePlatform.Utils.getLocalStorage('cart', { items: [] });
    }

    saveCart() {
        window.CafePlatform.Utils.setLocalStorage('cart', this.cart);
    }

    viewCart() {
        const sidebar = document.getElementById('cart-sidebar');
        const overlay = document.createElement('div');
        overlay.className = 'cart-overlay';
        overlay.onclick = closeCart;

        document.body.appendChild(overlay);
        sidebar.classList.add('open');
        overlay.classList.add('show');

        // Update global close function
        window.closeCart = () => {
            sidebar.classList.remove('open');
            overlay.classList.remove('show');
            setTimeout(() => overlay.remove(), 300);
        };
    }

    checkout() {
        if (this.cart.items.length === 0) {
            window.CafePlatform.Utils.showNotification('سبد خرید خالی است', 'warning');
            return;
        }

        // Show reservation modal with cart items
        this.showReservationModal();
    }

    showReservationModal() {
        // Implementation for reservation modal
        window.CafePlatform.Utils.showNotification('در حال توسعه...', 'info');
    }

    async loadUserReservations() {
        // Check if user is authenticated
        if (!window.CafePlatform.API.isAuthenticated()) {
            document.getElementById('user-reservations').innerHTML =
                '<div class="empty-state">برای مشاهده رزروها لطفا وارد شوید</div>';
            return;
        }

        try {
            const response = await window.CafePlatform.API.get('/reservations/reservations/');
            if (response.ok) {
                const data = await response.json();
                this.renderUserReservations(data.results || data);
            }
        } catch (error) {
            console.error('Failed to load reservations:', error);
        }
    }

    renderUserReservations(reservations) {
        const container = document.getElementById('user-reservations');

        if (!reservations.length) {
            container.innerHTML = '<div class="empty-state">هیچ رزروی یافت نشد</div>';
            return;
        }

        const html = reservations.map(reservation => `
            <div class="reservation-card ${reservation.status.toLowerCase()}">
                <div class="reservation-header">
                    <h3 class="reservation-title">${reservation.customer_name}</h3>
                    <span class="reservation-status status-${reservation.status.toLowerCase()}">
                        ${this.getStatusText(reservation.status)}
                    </span>
                </div>

                <div class="reservation-details">
                    <div class="reservation-detail">
                        <div class="detail-label">میز</div>
                        <div class="detail-value">${reservation.table_info}</div>
                    </div>

                    <div class="reservation-detail">
                        <div class="detail-label">تاریخ</div>
                        <div class="detail-value">${window.CafePlatform.Utils.formatDate(reservation.reservation_date)}</div>
                    </div>

                    <div class="reservation-detail">
                        <div class="detail-label">زمان</div>
                        <div class="detail-value">${window.CafePlatform.Utils.formatTime(reservation.reservation_time)}</div>
                    </div>

                    <div class="reservation-detail">
                        <div class="detail-label">تعداد نفرات</div>
                        <div class="detail-value">${reservation.number_of_guests}</div>
                    </div>
                </div>

                <div class="reservation-actions">
                    <button class="btn btn-sm btn-outline" onclick="viewReservationDetails(${reservation.id})">
                        مشاهده جزئیات
                    </button>
                    ${reservation.can_cancel ? `
                        <button class="btn btn-sm btn-danger" onclick="cancelReservation(${reservation.id})">
                            لغو رزرو
                        </button>
                    ` : ''}
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    async loadCafeInfo() {
        try {
            // Load working hours
            const hoursResponse = await window.CafePlatform.API.get(`/cafes/working-hours/?cafe=${this.cafeId}`);
            if (hoursResponse.ok) {
                const hoursData = await hoursResponse.json();
                this.renderWorkingHours(hoursData.results || hoursData);
            }
        } catch (error) {
            console.error('Failed to load cafe info:', error);
        }
    }

    renderWorkingHours(hours) {
        const container = document.getElementById('working-hours');

        const daysOrder = [6, 0, 1, 2, 3, 4, 5]; // Saturday to Friday
        const dayNames = {
            6: 'شنبه',
            0: 'یکشنبه',
            1: 'دوشنبه',
            2: 'سه‌شنبه',
            3: 'چهارشنبه',
            4: 'پنج‌شنبه',
            5: 'جمعه'
        };

        const html = daysOrder.map(dayOfWeek => {
            const dayHours = hours.find(h => h.day_of_week === dayOfWeek);
            return `
                <div class="working-hours-item">
                    <span class="day-name">${dayNames[dayOfWeek]}</span>
                    <span class="day-hours">
                        ${dayHours ?
                            (dayHours.is_closed ?
                                '<span class="day-closed">تعطیل</span>' :
                                `${dayHours.opening_time} - ${dayHours.closing_time}`
                            ) :
                            'تعطیل'
                        }
                    </span>
                </div>
            `;
        }).join('');

        container.innerHTML = html;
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
}

// Global functions
function closeCart() {
    if (window.closeCart) {
        window.closeCart();
    }
}

function viewReservationDetails(id) {
    console.log('View reservation details:', id);
}

function cancelReservation(id) {
    console.log('Cancel reservation:', id);
}

// Initialize customer panel when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    if (typeof CAFE_ID !== 'undefined') {
        window.customerPanel = new CustomerPanel(CAFE_ID);
    }
});