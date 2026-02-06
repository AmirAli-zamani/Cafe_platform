/**
 * Cafe Platform - Main JavaScript
 * Modern ES6+ JavaScript with no dependencies
 */

// API Client Class
class APIClient {
  constructor(baseURL = '/api/v1') {
    this.baseURL = baseURL;
    this.token = localStorage.getItem('access_token');
    this.refreshToken = localStorage.getItem('refresh_token');
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    // Add authorization header if token exists
    if (this.token) {
      config.headers['Authorization'] = `Bearer ${this.token}`;
    }

    try {
      const response = await fetch(url, config);

      // Handle token refresh
      if (response.status === 401 && this.refreshToken) {
        const newToken = await this.refreshAccessToken();
        if (newToken) {
          config.headers['Authorization'] = `Bearer ${newToken}`;
          return fetch(url, config);
        }
      }

      return response;
    } catch (error) {
      console.error('API Request failed:', error);
      throw error;
    }
  }

  async get(endpoint, params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const url = queryString ? `${endpoint}?${queryString}` : endpoint;
    return this.request(url);
  }

  async post(endpoint, data = {}) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async put(endpoint, data = {}) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async patch(endpoint, data = {}) {
    return this.request(endpoint, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  async delete(endpoint) {
    return this.request(endpoint, {
      method: 'DELETE',
    });
  }

  async refreshAccessToken() {
    try {
      const response = await fetch(`${this.baseURL}/auth/token/refresh/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          refresh: this.refreshToken,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        this.token = data.access;
        localStorage.setItem('access_token', data.access);
        return data.access;
      } else {
        this.logout();
        return null;
      }
    } catch (error) {
      console.error('Token refresh failed:', error);
      this.logout();
      return null;
    }
  }

  setTokens(access, refresh) {
    this.token = access;
    this.refreshToken = refresh;
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
  }

  logout() {
    this.token = null;
    this.refreshToken = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    window.location.href = '/login/';
  }

  isAuthenticated() {
    return !!this.token;
  }

  getCurrentUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
  }

  setCurrentUser(user) {
    localStorage.setItem('user', JSON.stringify(user));
  }
}

// Global API client instance
const api = new APIClient();

// Utility Functions
const utils = {
  // DOM manipulation helpers
  $(selector, context = document) {
    return context.querySelector(selector);
  },

  $$(selector, context = document) {
    return Array.from(context.querySelectorAll(selector));
  },

  createElement(tag, attributes = {}, children = []) {
    const element = document.createElement(tag);

    // Set attributes
    Object.entries(attributes).forEach(([key, value]) => {
      if (key === 'className') {
        element.className = value;
      } else if (key === 'textContent') {
        element.textContent = value;
      } else if (key === 'innerHTML') {
        element.innerHTML = value;
      } else if (key.startsWith('on') && typeof value === 'function') {
        element.addEventListener(key.slice(2).toLowerCase(), value);
      } else {
        element.setAttribute(key, value);
      }
    });

    // Add children
    children.forEach(child => {
      if (typeof child === 'string') {
        element.appendChild(document.createTextNode(child));
      } else {
        element.appendChild(child);
      }
    });

    return element;
  },

  // Show/hide loading spinner
  showLoading(element = document.body) {
    const spinner = this.createElement('div', {
      className: 'spinner',
      'aria-label': 'Loading',
    });
    element.appendChild(spinner);
    element.classList.add('loading');
    return spinner;
  },

  hideLoading(element = document.body) {
    const spinner = this.$('.spinner', element);
    if (spinner) {
      spinner.remove();
    }
    element.classList.remove('loading');
  },

  // Show notification/toast with enhanced animations
  showNotification(message, type = 'info', duration = 3000) {
    // Remove existing notifications
    const existingNotifications = utils.$$('.notification');
    existingNotifications.forEach(notification => {
      notification.classList.remove('show');
      setTimeout(() => notification.remove(), 300);
    });

    const notification = this.createElement('div', {
      className: `notification notification-${type}`,
      innerHTML: `
        <div class="notification-content">
          <span class="notification-icon">${this.getNotificationIcon(type)}</span>
          <span class="notification-message">${message}</span>
        </div>
        <button class="notification-close" onclick="this.parentElement.classList.remove('show'); setTimeout(() => this.parentElement.remove(), 300);">
          ×
        </button>
      `,
    });

    document.body.appendChild(notification);

    // Trigger animation
    setTimeout(() => notification.classList.add('show'), 10);

    // Auto hide
    if (duration > 0) {
      setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
      }, duration);
    }

    return notification;
  },

  getNotificationIcon(type) {
    const icons = {
      success: '✓',
      error: '✕',
      warning: '⚠',
      info: 'ℹ'
    };
    return icons[type] || icons.info;
  },

  // Show success animation
  showSuccessAnimation(message = 'عملیات با موفقیت انجام شد!', callback = null) {
    const animation = this.createElement('div', {
      className: 'success-animation',
      innerHTML: `
        <div class="success-checkmark"></div>
        <p>${message}</p>
      `,
    });

    document.body.appendChild(animation);

    // Trigger animation
    setTimeout(() => animation.classList.add('show'), 10);

    // Auto hide and callback
    setTimeout(() => {
      animation.classList.remove('show');
      setTimeout(() => {
        animation.remove();
        if (callback) callback();
      }, 500);
    }, 3000);

    return animation;
  },

  // Add ripple effect to elements
  addRippleEffect(element) {
    element.classList.add('ripple');
    return element;
  },

  // Animate elements with stagger effect
  animateStagger(elements, delay = 100) {
    elements.forEach((element, index) => {
      setTimeout(() => {
        element.classList.add('stagger-animation');
      }, index * delay);
    });
  },

  // Create skeleton loading
  createSkeleton(type = 'text') {
    const skeleton = this.createElement('div', {
      className: `skeleton skeleton-${type}`,
    });
    return skeleton;
  },

  // Smooth scroll to element
  smoothScrollTo(element, offset = 0) {
    const elementPosition = element.getBoundingClientRect().top;
    const offsetPosition = elementPosition + window.pageYOffset - offset;

    window.scrollTo({
      top: offsetPosition,
      behavior: 'smooth'
    });
  },

  // Form validation
  validateForm(form) {
    const inputs = this.$$('input, select, textarea', form);
    let isValid = true;

    inputs.forEach(input => {
      const errorElement = this.$(`[data-error="${input.name}"]`, form);

      // Clear previous errors
      input.classList.remove('error');
      if (errorElement) {
        errorElement.textContent = '';
        errorElement.classList.remove('error');
      }

      // Check required fields
      if (input.hasAttribute('required') && !input.value.trim()) {
        this.showFieldError(input, 'This field is required');
        isValid = false;
      }

      // Email validation
      if (input.type === 'email' && input.value && !this.isValidEmail(input.value)) {
        this.showFieldError(input, 'Please enter a valid email address');
        isValid = false;
      }

      // Phone validation
      if (input.name === 'phone' && input.value && !this.isValidPhone(input.value)) {
        this.showFieldError(input, 'Please enter a valid phone number');
        isValid = false;
      }
    });

    return isValid;
  },

  showFieldError(input, message) {
    input.classList.add('error');
    const errorElement = this.$(`[data-error="${input.name}"]`);
    if (errorElement) {
      errorElement.textContent = message;
      errorElement.classList.add('error');
    }
  },

  isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  },

  isValidPhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''));
  },

  // Date formatting
  formatDate(date, options = {}) {
    const defaultOptions = {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    };

    return new Intl.DateTimeFormat('fa-IR', { ...defaultOptions, ...options }).format(new Date(date));
  },

  formatTime(time) {
    return new Date(`1970-01-01T${time}`).toLocaleTimeString('fa-IR', {
      hour: '2-digit',
      minute: '2-digit',
    });
  },

  formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('fa-IR', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  },

  // Debounce function
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Local storage helpers
  setLocalStorage(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error('LocalStorage set failed:', error);
    }
  },

  getLocalStorage(key, defaultValue = null) {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : defaultValue;
    } catch (error) {
      console.error('LocalStorage get failed:', error);
      return defaultValue;
    }
  },

  removeLocalStorage(key) {
    localStorage.removeItem(key);
  },
};

// Component Base Class
class Component {
  constructor(element) {
    this.element = element;
    this.init();
  }

  init() {
    // Override in subclasses
  }

  destroy() {
    // Override in subclasses
  }

  $(selector) {
    return utils.$(selector, this.element);
  }

  $$(selector) {
    return utils.$$(selector, this.element);
  }

  emit(eventName, detail = {}) {
    const event = new CustomEvent(eventName, {
      detail,
      bubbles: true,
    });
    this.element.dispatchEvent(event);
  }

  on(eventName, handler) {
    this.element.addEventListener(eventName, handler);
  }
}

// Modal Component
class Modal extends Component {
  constructor(options = {}) {
    const element = utils.createElement('div', {
      className: 'modal',
    });

    super(element);

    this.options = {
      size: 'md',
      backdrop: true,
      keyboard: true,
      ...options,
    };

    this.render();
  }

  render() {
    const { title, content, footer, size } = this.options;

    this.element.innerHTML = `
      <div class="modal-dialog modal-${size}">
        <div class="modal-header">
          <h5 class="modal-title">${title || ''}</h5>
          <button type="button" class="modal-close" aria-label="Close">
            <span aria-hidden="true">&times;</span>
          </button>
        </div>
        <div class="modal-body">
          ${content || ''}
        </div>
        ${footer ? `<div class="modal-footer">${footer}</div>` : ''}
      </div>
    `;

    this.bindEvents();
  }

  bindEvents() {
    // Close button
    const closeBtn = this.$('.modal-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', () => this.hide());
    }

    // Backdrop click
    if (this.options.backdrop) {
      this.element.addEventListener('click', (e) => {
        if (e.target === this.element) {
          this.hide();
        }
      });
    }

    // Keyboard events
    if (this.options.keyboard) {
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && this.element.classList.contains('show')) {
          this.hide();
        }
      });
    }
  }

  show() {
    document.body.appendChild(this.element);
    document.body.style.overflow = 'hidden';

    // Trigger animation
    setTimeout(() => {
      this.element.classList.add('show');
    }, 10);

    this.emit('show');
  }

  hide() {
    this.element.classList.remove('show');
    document.body.style.overflow = '';

    setTimeout(() => {
      if (this.element.parentNode) {
        this.element.parentNode.removeChild(this.element);
      }
    }, 300);

    this.emit('hide');
  }
}

// Form Component
class Form extends Component {
  constructor(element, options = {}) {
    super(element);

    this.options = {
      validateOnChange: true,
      submitOnEnter: true,
      ...options,
    };

    this.isValid = true;
  }

  init() {
    this.bindEvents();
  }

  bindEvents() {
    const form = this.element;

    // Form submission
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      this.handleSubmit();
    });

    // Input validation
    if (this.options.validateOnChange) {
      const inputs = utils.$$('input, select, textarea', form);
      inputs.forEach(input => {
        input.addEventListener('blur', () => this.validateField(input));
        input.addEventListener('input', utils.debounce(() => this.validateField(input), 300));
      });
    }

    // Enter key submission
    if (this.options.submitOnEnter) {
      form.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && e.target.tagName !== 'TEXTAREA') {
          e.preventDefault();
          this.handleSubmit();
        }
      });
    }
  }

  validateField(field) {
    const value = field.value.trim();
    const rules = this.getValidationRules(field);

    let isValid = true;
    let errorMessage = '';

    // Required validation
    if (rules.required && !value) {
      isValid = false;
      errorMessage = 'This field is required';
    }

    // Email validation
    if (rules.email && value && !utils.isValidEmail(value)) {
      isValid = false;
      errorMessage = 'Please enter a valid email address';
    }

    // Phone validation
    if (rules.phone && value && !utils.isValidPhone(value)) {
      isValid = false;
      errorMessage = 'Please enter a valid phone number';
    }

    // Min length validation
    if (rules.minLength && value.length < rules.minLength) {
      isValid = false;
      errorMessage = `Minimum length is ${rules.minLength} characters`;
    }

    // Custom validation
    if (rules.custom && typeof rules.custom === 'function') {
      const result = rules.custom(value);
      if (result !== true) {
        isValid = false;
        errorMessage = result;
      }
    }

    this.showFieldError(field, isValid ? '' : errorMessage);
    return isValid;
  }

  getValidationRules(field) {
    const rules = {};

    // HTML5 attributes
    if (field.hasAttribute('required')) rules.required = true;
    if (field.type === 'email') rules.email = true;
    if (field.name === 'phone' || field.name === 'phone_number') rules.phone = true;

    // Data attributes
    if (field.dataset.minLength) rules.minLength = parseInt(field.dataset.minLength);
    if (field.dataset.custom) rules.custom = new Function('value', field.dataset.custom);

    return rules;
  }

  showFieldError(field, message) {
    field.classList.toggle('error', !!message);

    const errorElement = utils.$(`[data-error="${field.name}"]`, this.element);
    if (errorElement) {
      errorElement.textContent = message;
      errorElement.classList.toggle('error', !!message);
    }
  }

  validate() {
    const inputs = utils.$$('input, select, textarea', this.element);
    let isValid = true;

    inputs.forEach(input => {
      if (!this.validateField(input)) {
        isValid = false;
      }
    });

    this.isValid = isValid;
    return isValid;
  }

  getData() {
    const formData = new FormData(this.element);
    const data = {};

    for (let [key, value] of formData.entries()) {
      data[key] = value;
    }

    return data;
  }

  setData(data) {
    Object.entries(data).forEach(([key, value]) => {
      const input = utils.$(`[name="${key}"]`, this.element);
      if (input) {
        input.value = value;
      }
    });
  }

  async handleSubmit() {
    if (!this.validate()) {
      return;
    }

    const data = this.getData();

    // Show loading
    const submitBtn = utils.$('[type="submit"]', this.element);
    const originalText = submitBtn ? submitBtn.textContent : '';
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<div class="spinner"></div> Submitting...';
    }

    try {
      const result = await this.options.onSubmit(data);
      this.emit('success', result);

      if (this.options.successMessage) {
        utils.showNotification(this.options.successMessage, 'success');
      }
    } catch (error) {
      this.emit('error', error);

      if (error.response) {
        const errors = await error.response.json();
        this.handleErrors(errors);
      } else {
        utils.showNotification('An error occurred. Please try again.', 'error');
      }
    } finally {
      // Hide loading
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
      }
    }
  }

  handleErrors(errors) {
    Object.entries(errors).forEach(([field, messages]) => {
      const input = utils.$(`[name="${field}"]`, this.element);
      if (input) {
        const message = Array.isArray(messages) ? messages[0] : messages;
        this.showFieldError(input, message);
      }
    });
  }

  reset() {
    this.element.reset();
    // Clear error states
    utils.$$('.error', this.element).forEach(el => {
      el.classList.remove('error');
      if (el.tagName === 'INPUT' || el.tagName === 'SELECT' || el.tagName === 'TEXTAREA') {
        el.classList.remove('error');
      }
    });
  }
}

// Theme Manager
class ThemeManager {
  constructor() {
    this.currentTheme = null;
    this.themeVariables = {};
  }

  async loadTheme(cafeId) {
    try {
      const response = await api.get(`/branding/cafes/${cafeId}/active-theme/`);
      if (response.ok) {
        const theme = await response.json();
        this.applyTheme(theme);
        return theme;
      }
    } catch (error) {
      console.error('Failed to load theme:', error);
    }
    return null;
  }

  applyTheme(theme) {
    this.currentTheme = theme;
    this.themeVariables = theme.css_variables || {};

    // Apply CSS variables to root
    const root = document.documentElement;
    Object.entries(this.themeVariables).forEach(([property, value]) => {
      root.style.setProperty(property, value);
    });

    // Apply background image/video if available
    this.applyBackground(theme);

    this.emit('themeChanged', theme);
  }

  applyBackground(theme) {
    const body = document.body;

    // Remove existing background
    body.style.backgroundImage = '';
    body.style.backgroundColor = '';

    if (theme.background_image) {
      body.style.backgroundImage = `url(${theme.background_image})`;
      body.style.backgroundSize = 'cover';
      body.style.backgroundPosition = 'center';
      body.style.backgroundRepeat = 'no-repeat';
    } else {
      body.style.backgroundColor = theme.background_primary || '#ffffff';
    }

    // Apply overlay if specified
    if (theme.background_overlay_color && theme.background_overlay_opacity > 0) {
      body.style.position = 'relative';
      const overlay = document.createElement('div');
      overlay.style.position = 'fixed';
      overlay.style.top = '0';
      overlay.style.left = '0';
      overlay.style.width = '100%';
      overlay.style.height = '100%';
      overlay.style.backgroundColor = theme.background_overlay_color;
      overlay.style.opacity = theme.background_overlay_opacity;
      overlay.style.pointerEvents = 'none';
      overlay.style.zIndex = '-1';

      // Remove existing overlay
      const existingOverlay = document.getElementById('theme-overlay');
      if (existingOverlay) {
        existingOverlay.remove();
      }

      overlay.id = 'theme-overlay';
      document.body.appendChild(overlay);
    }
  }

  getCSSVariable(name) {
    return this.themeVariables[name] || getComputedStyle(document.documentElement).getPropertyValue(name);
  }

  on(event, callback) {
    document.addEventListener(event, callback);
  }

  emit(event, data) {
    const customEvent = new CustomEvent(event, { detail: data });
    document.dispatchEvent(customEvent);
  }
}

// Global theme manager instance
const themeManager = new ThemeManager();

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  // Check authentication
  if (api.isAuthenticated()) {
    const user = api.getCurrentUser();
    if (user) {
      // Load user theme if cafe admin
      if (user.is_cafe_admin && user.cafe) {
        themeManager.loadTheme(user.cafe);
      }
    }
  }

  // Initialize forms
  utils.$$('form[data-component="form"]').forEach(formElement => {
    new Form(formElement, {
      onSubmit: async (data) => {
        const action = formElement.dataset.action;
        const method = formElement.dataset.method || 'POST';

        if (method.toUpperCase() === 'POST') {
          return api.post(action, data);
        } else if (method.toUpperCase() === 'PUT') {
          return api.put(action, data);
        } else if (method.toUpperCase() === 'PATCH') {
          return api.patch(action, data);
        }
      },
      successMessage: formElement.dataset.successMessage,
    });
  });
});

// Export for global use
window.CafePlatform = {
  API: api,
  Utils: utils,
  Component,
  Modal,
  Form,
  ThemeManager: themeManager,
};