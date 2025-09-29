# Life Helper
#### Video Demo: https://youtu.be/PYjPMZk93aQ
#### Description:

## Overview 
Life Helper is an online platform designed to connect experienced service providers with community members
seeking their expertise. Whether it's plumbing, electrical, graphic design, or other professional services,
the platform makes it easy for service providers to showcase their offerings and enables customers to discover
and book their services.

The motivation for this project stems from a real gap in my community (Oman): Many people possess valuable skills 
but lack an effective channel to reach potential customers, while customers often struggle to find reliable 
service providers. This project aims to bridge this gap by creating a transparent, easy-to-use, and trustworthy system.

---

## Technologies Used
- **Python and Flask**: For backend logic and routing.
- **SQL (MySQL)**: For managing relational data such as users, services, reservations, payments, and reviews.
- **HTML and Jenga**: For structuring pages and displaying dynamic content.
- **CSS and Bootstrap**: For responsive and clean user interfaces.
- **JavaScript**: For interactivity, live search, and asynchronous operations.

Combined, these technologies create a fully integrated web application, 
where the frontend and backend work seamlessly to deliver functionality.

---

## Database Design
The project uses a database called "lifehelper," which contains several relational tables:

- **User**: Stores user data (username, password hash, role, contact information, bio, profile picture).
- **Service**: Contains services published by service providers (title, description, category, price, location, prepaid tag).
- **Service_Image**: Manages multiple images associated with the service.
- **Booking**: Tracks customer bookings (status, notes, date).
- **Payment**: Records payments associated with bookings (amount, payment method, date).
- **Review**: Collects customer ratings and reviews associated with payments.

This design ensures a clear separation of responsibilities and supports relationships between services,
service providers, and customers.

---

## main Features and Routes
Here is an overview of the most important routes and their roles:

- **`/` (Home)**: Welcomes users. Redirects registered users to `/service`.
- **`/register` and `/login`**: Authenticate users and create an account with a password hash.
- **`/service`**: Displays all available services with details, photos, ratings, and a search function.
- **`/addservice`**: Allows service providers to add new services with multiple photos.
- **`/servicedetail/<id>`**: Displays full service details, service provider information, and ratings.
- **`/profile/<id>`**: Allows users to manage their profiles, update information, and upload photos.
- **`/myservice`**: Service providers can view and manage their published services.
- **`/book/<int:service_id>`**: Booking page. If the service requires advance payment, captures amount + method and inserts a payment record alongside the booking.
- **`/myorder`**: Displays bookings, with different views depending on whether the user is a customer or a service provider.
- **`/update_status/<booking_id>`**: Enables service providers to update booking status (pending, confirmed, executed, canceled).
- **`/api/services/search`**: A JSON API for the live search functionality.
- **`/api/review`**: Allows customers to submit ratings and comments asynchronously.
- **`/logout`**: Clears the session and logs the user out.
- **`/about`**: A static information page about the platform.
- **`/apology`**: A generic error page for viewing issues in a user-friendly manner. 

---

## Design Decisions
Among the most important decisions made during development:

- **Relational database structure**: Splitting data into multiple unified tables ensures flexibility (such as supporting multiple images per service, or multiple payments per booking).
- **Role-based redirection**: The system redirects users differently based on their role (customer vs. service provider) to personalize the experience.
- **Using JSON APIs**: Live search and asynchronous reviews improve the user experience without requiring a full page reload.
- **Security**: Passwords are hashed before storage, uploaded files are sanitized using `secure_filename`, and role checks prevent unauthorized actions.
- **UI/UX consistency**: Templates extend from a common layout, with Bootstrap ensuring responsiveness.

---

## Files and Structure
- **`app.py`**: The main Flask application containing the routes and logic.
- **`templates/`**: All HTML templates (layout.html, service.html, register.html, etc.).
- **`static/`**: CSS and uploaded images and profile images and service images.
- **`helpers.py`**: Helper functions (e.g., database connection, file validation).
- **`README.md`**: Project documentation.
- **`tables.sql`**: All tables of database 

---

## Challenges and Future Improvements
- **Challenges**: Securely handling file uploads, ensuring smooth, asynchronous interactions, and normalizing 
SQL queries to improve performance. Debugging JavaScript interactions with Flask pipelines also required additional attention.
- **Future Improvements**:
- Implementing notifications for bookings and status updates.
- Adding a chat system between service providers and customers.
- Expanding payment integration beyond registration.
- Improving search filters (by category, price range, rating).  

---

## AI Acknowledgment
During development, I used ChatGPT to better understand some programming concepts, debug JavaScript, 
and resolve booking and review route issues. The system's design, architecture, and core implementation 
were independently designed by me, with AI serving as a supporting tool.  

---

## Conclusion
The Life Helper project is not just a programming exercise; it is a practical attempt to solve a real-world 
problem by connecting service providers and customers in an organized and efficient manner. 
By combining back-end logic, database design, and front-end interaction, the project reflects a 
complete software development cycle and highlights the skills acquired during the CS50x course.