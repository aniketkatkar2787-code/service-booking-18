from flask import Flask, render_template_string, request, jsonify
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)

# In-memory database for bookings
bookings = []
booking_id_counter = 1

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Service Booking System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
            animation: slideDown 0.5s ease-out;
        }

        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        header p {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .topic-banner {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: white;
            animation: fadeIn 0.5s ease-out;
        }

        .topic-banner h3 {
            font-size: 1.3em;
            margin-bottom: 10px;
            color: #fff;
        }

        .topic-banner p {
            font-size: 0.95em;
            line-height: 1.6;
            opacity: 0.95;
        }

        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }

        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
        }

        .card {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            animation: fadeIn 0.5s ease-out;
        }

        .card h2 {
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.8em;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
            font-size: 0.95em;
        }

        input, select, textarea {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 0.95em;
            transition: all 0.3s ease;
            font-family: inherit;
        }

        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        textarea {
            resize: vertical;
            min-height: 80px;
        }

        .button-group {
            display: flex;
            gap: 10px;
            margin-top: 30px;
        }

        button {
            flex: 1;
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .btn-submit {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-submit:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }

        .btn-clear {
            background: #f5f5f5;
            color: #333;
            border: 2px solid #e0e0e0;
        }

        .btn-clear:hover {
            background: #e0e0e0;
        }

        .btn-delete {
            background: #ff6b6b;
            color: white;
            padding: 8px 15px;
            font-size: 0.9em;
        }

        .btn-delete:hover {
            background: #ff5252;
        }

        .btn-edit {
            background: #4ecdc4;
            color: white;
            padding: 8px 15px;
            font-size: 0.9em;
        }

        .btn-edit:hover {
            background: #45b7aa;
        }

        .services-list {
            display: grid;
            gap: 15px;
            margin-bottom: 20px;
        }

        .service-item {
            padding: 12px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            background: #f9f9f9;
        }

        .service-item:hover {
            border-color: #667eea;
            background: #f0f0ff;
            transform: translateX(5px);
        }

        .service-item.selected {
            background: #e8e8ff;
            border-color: #667eea;
            font-weight: 600;
        }

        .service-name {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .service-price {
            color: #667eea;
            font-weight: 600;
            font-size: 1.1em;
        }

        .bookings-list {
            max-height: 600px;
            overflow-y: auto;
        }

        .booking-card {
            background: #f9f9f9;
            border-left: 5px solid #667eea;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
            transition: all 0.3s ease;
        }

        .booking-card:hover {
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transform: translateX(5px);
        }

        .booking-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }

        .booking-id {
            color: #667eea;
            font-weight: 600;
            font-size: 0.9em;
        }

        .booking-status {
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
        }

        .status-pending {
            background: #fff3cd;
            color: #856404;
        }

        .status-confirmed {
            background: #d4edda;
            color: #155724;
        }

        .booking-details {
            color: #666;
            font-size: 0.95em;
            line-height: 1.6;
            margin-bottom: 10px;
        }

        .booking-details p {
            margin-bottom: 5px;
        }

        .booking-label {
            font-weight: 600;
            color: #333;
        }

        .booking-actions {
            display: flex;
            gap: 10px;
            margin-top: 10px;
            flex-wrap: wrap;
        }

        .alert {
            padding: 15px 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            animation: slideIn 0.3s ease-out;
        }

        .alert-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .alert-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .alert-info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }

        .no-bookings {
            text-align: center;
            padding: 40px;
            color: #999;
            font-size: 1.1em;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }

        .stat-box {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }

        .stat-number {
            font-size: 2em;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 5px;
        }

        .stat-label {
            color: #666;
            font-size: 0.9em;
        }

        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes fadeIn {
            from {
                opacity: 0;
            }
            to {
                opacity: 1;
            }
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateX(-30px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }

        .time-slot-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
            gap: 10px;
            margin-bottom: 20px;
        }

        .time-slot {
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            background: white;
            font-size: 0.9em;
        }

        .time-slot:hover {
            border-color: #667eea;
        }

        .time-slot.selected {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }

        .time-slot.disabled {
            opacity: 0.5;
            cursor: not-allowed;
            background: #f5f5f5;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛠️ Service Booking System</h1>
            <p>Professional Service Management Platform</p>
        </header>

        <!-- Topic Banner -->
        <div class="topic-banner">
            <h3>📚 About This Project</h3>
            <p>
                This is a <strong>Complete Service Booking System</strong> built with Flask, HTML, CSS, and JavaScript. 
                It demonstrates modern web development practices including:
            </p>
            <ul style="margin-left: 20px; margin-top: 10px; line-height: 2;">
                <li>✅ RESTful API design with Flask backend</li>
                <li>✅ Responsive UI with modern CSS Grid & Flexbox</li>
                <li>✅ Dynamic form handling with JavaScript</li>
                <li>✅ Real-time statistics and analytics</li>
                <li>✅ Service management and booking workflow</li>
                <li>✅ Status tracking (Pending/Confirmed)</li>
                <li>✅ In-memory data storage with CRUD operations</li>
                <li>✅ Beautiful animations and transitions</li>
            </ul>
        </div>

        <div id="alertContainer"></div>

        <div class="stats">
            <div class="stat-box">
                <div class="stat-number" id="totalBookings">0</div>
                <div class="stat-label">Total Bookings</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" id="pendingBookings">0</div>
                <div class="stat-label">Pending</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" id="confirmedBookings">0</div>
                <div class="stat-label">Confirmed</div>
            </div>
        </div>

        <div class="main-content">
            <!-- Booking Form -->
            <div class="card">
                <h2>📋 New Booking</h2>
                <form id="bookingForm">
                    <div class="form-group">
                        <label for="customerName">Customer Name *</label>
                        <input type="text" id="customerName" required placeholder="Enter your full name">
                    </div>

                    <div class="form-group">
                        <label for="customerEmail">Email Address *</label>
                        <input type="email" id="customerEmail" required placeholder="your@email.com">
                    </div>

                    <div class="form-group">
                        <label for="customerPhone">Phone Number *</label>
                        <input type="tel" id="customerPhone" required placeholder="+1 (555) 000-0000">
                    </div>

                    <div class="form-group">
                        <label>Select Service *</label>
                        <div class="services-list" id="servicesList"></div>
                    </div>

                    <div class="form-group">
                        <label for="bookingDate">Booking Date *</label>
                        <input type="date" id="bookingDate" required>
                    </div>

                    <div class="form-group">
                        <label for="bookingTime">Preferred Time *</label>
                        <input type="time" id="bookingTime" required>
                    </div>

                    <div class="form-group">
                        <label for="notes">Additional Notes</label>
                        <textarea id="notes" placeholder="Any special requests or details..."></textarea>
                    </div>

                    <div class="button-group">
                        <button type="submit" class="btn-submit">✓ Book Service</button>
                        <button type="reset" class="btn-clear">Clear Form</button>
                    </div>
                </form>
            </div>

            <!-- Bookings List -->
            <div class="card">
                <h2>📅 Your Bookings</h2>
                <div class="bookings-list" id="bookingsList">
                    <div class="no-bookings">No bookings yet. Create one to get started!</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Services database
        const services = [
            { id: 1, name: 'Plumbing Service', price: 50 },
            { id: 2, name: 'Electrical Service', price: 75 },
            { id: 3, name: 'Cleaning Service', price: 40 },
            { id: 4, name: 'Painting Service', price: 60 },
            { id: 5, name: 'Carpentry Service', price: 80 },
            { id: 6, name: 'HVAC Service', price: 100 }
        ];

        let selectedService = null;

        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            loadServices();
            loadBookings();
            setMinDate();
            document.getElementById('bookingForm').addEventListener('submit', handleBooking);
        });

        function loadServices() {
            const servicesList = document.getElementById('servicesList');
            servicesList.innerHTML = services.map(service => `
                <div class="service-item" data-id="${service.id}" onclick="selectService(${service.id})">
                    <div class="service-name">
                        <span>${service.name}</span>
                        <span class="service-price">$${service.price}</span>
                    </div>
                </div>
            `).join('');
        }

        function selectService(serviceId) {
            document.querySelectorAll('.service-item').forEach(item => {
                item.classList.remove('selected');
            });
            document.querySelector(`[data-id="${serviceId}"]`).classList.add('selected');
            selectedService = services.find(s => s.id === serviceId);
        }

        function setMinDate() {
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('bookingDate').setAttribute('min', today);
        }

        function handleBooking(e) {
            e.preventDefault();

            if (!selectedService) {
                showAlert('Please select a service', 'error');
                return;
            }

            const booking = {
                customerName: document.getElementById('customerName').value,
                customerEmail: document.getElementById('customerEmail').value,
                customerPhone: document.getElementById('customerPhone').value,
                service: selectedService.name,
                servicePrice: selectedService.price,
                bookingDate: document.getElementById('bookingDate').value,
                bookingTime: document.getElementById('bookingTime').value,
                notes: document.getElementById('notes').value,
                status: 'pending',
                createdAt: new Date().toISOString()
            };

            fetch('/api/bookings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(booking)
            })
            .then(response => response.json())
            .then(data => {
                showAlert(`Booking confirmed! Booking ID: ${data.id}`, 'success');
                document.getElementById('bookingForm').reset();
                selectedService = null;
                loadBookings();
                document.querySelectorAll('.service-item').forEach(item => {
                    item.classList.remove('selected');
                });
            })
            .catch(error => {
                showAlert('Error creating booking. Please try again.', 'error');
                console.error(error);
            });
        }

        function loadBookings() {
            fetch('/api/bookings')
            .then(response => response.json())
            .then(bookings => {
                updateStats(bookings);
                displayBookings(bookings);
            })
            .catch(error => console.error(error));
        }

        function displayBookings(bookings) {
            const bookingsList = document.getElementById('bookingsList');
            
            if (bookings.length === 0) {
                bookingsList.innerHTML = '<div class="no-bookings">No bookings yet. Create one to get started!</div>';
                return;
            }

            bookingsList.innerHTML = bookings.map(booking => `
                <div class="booking-card">
                    <div class="booking-header">
                        <span class="booking-id">Booking #${booking.id}</span>
                        <span class="booking-status status-${booking.status}">${booking.status.toUpperCase()}</span>
                    </div>
                    <div class="booking-details">
                        <p><span class="booking-label">Name:</span> ${booking.customerName}</p>
                        <p><span class="booking-label">Service:</span> ${booking.service} - $${booking.servicePrice}</p>
                        <p><span class="booking-label">Date & Time:</span> ${formatDate(booking.bookingDate)} at ${booking.bookingTime}</p>
                        <p><span class="booking-label">Contact:</span> ${booking.customerEmail} | ${booking.customerPhone}</p>
                        ${booking.notes ? `<p><span class="booking-label">Notes:</span> ${booking.notes}</p>` : ''}
                    </div>
                    <div class="booking-actions">
                        <button class="btn-edit" onclick="confirmBooking(${booking.id})">✓ Confirm</button>
                        <button class="btn-delete" onclick="deleteBooking(${booking.id})">✕ Cancel</button>
                    </div>
                </div>
            `).join('');
        }

        function updateStats(bookings) {
            document.getElementById('totalBookings').textContent = bookings.length;
            document.getElementById('pendingBookings').textContent = bookings.filter(b => b.status === 'pending').length;
            document.getElementById('confirmedBookings').textContent = bookings.filter(b => b.status === 'confirmed').length;
        }

        function confirmBooking(id) {
            fetch(`/api/bookings/${id}`, {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ status: 'confirmed' })
            })
            .then(response => response.json())
            .then(data => {
                showAlert('Booking confirmed!', 'success');
                loadBookings();
            })
            .catch(error => {
                showAlert('Error confirming booking.', 'error');
                console.error(error);
            });
        }

        function deleteBooking(id) {
            if (confirm('Are you sure you want to cancel this booking?')) {
                fetch(`/api/bookings/${id}`, {
                    method: 'DELETE'
                })
                .then(response => response.json())
                .then(data => {
                    showAlert('Booking cancelled.', 'success');
                    loadBookings();
                })
                .catch(error => {
                    showAlert('Error cancelling booking.', 'error');
                    console.error(error);
                });
            }
        }

        function formatDate(dateString) {
            const options = { year: 'numeric', month: 'short', day: 'numeric' };
            return new Date(dateString + 'T00:00:00').toLocaleDateString('en-US', options);
        }

        function showAlert(message, type) {
            const alertContainer = document.getElementById('alertContainer');
            const alertId = 'alert-' + Date.now();
            const alertHtml = `
                <div class="alert alert-${type}" id="${alertId}">
                    ${message}
                </div>
            `;
            alertContainer.insertAdjacentHTML('beforeend', alertHtml);
            
            setTimeout(() => {
                const alert = document.getElementById(alertId);
                if (alert) alert.remove();
            }, 4000);
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/bookings', methods=['GET', 'POST'])
def manage_bookings():
    global booking_id_counter
    
    if request.method == 'POST':
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['customerName', 'customerEmail', 'customerPhone', 'service', 'bookingDate', 'bookingTime']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        booking = {
            'id': booking_id_counter,
            'customerName': data.get('customerName'),
            'customerEmail': data.get('customerEmail'),
            'customerPhone': data.get('customerPhone'),
            'service': data.get('service'),
            'servicePrice': data.get('servicePrice'),
            'bookingDate': data.get('bookingDate'),
            'bookingTime': data.get('bookingTime'),
            'notes': data.get('notes', ''),
            'status': 'pending',
            'createdAt': datetime.now().isoformat()
        }
        
        bookings.append(booking)
        booking_id_counter += 1
        
        return jsonify(booking), 201
    
    else:  # GET
        return jsonify(bookings), 200

@app.route('/api/bookings/<int:booking_id>', methods=['PATCH', 'DELETE'])
def manage_single_booking(booking_id):
    global bookings
    
    booking = next((b for b in bookings if b['id'] == booking_id), None)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    if request.method == 'PATCH':
        data = request.get_json()
        if 'status' in data:
            booking['status'] = data['status']
        
        return jsonify(booking), 200
    
    elif request.method == 'DELETE':
        bookings = [b for b in bookings if b['id'] != booking_id]
        return jsonify({'message': 'Booking deleted'}), 200

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Service Booking System")
    print("="*60)
    print("\n📱 Starting Flask server...")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("\n✨ Features:")
    print("   • Book services with customer details")
    print("   • Select from 6 different services")
    print("   • Manage booking status (pending/confirmed)")
    print("   • View real-time statistics")
    print("   • Cancel or confirm bookings")
    print("\n💡 Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
