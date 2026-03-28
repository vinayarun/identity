# Development Notes

## Backend API URL Configuration

**Action Required:**

- The `BASE_URL` defined in `app/src/main/java/com/vinay/identity_app/di/NetworkModule.kt` is currently set to `"http://10.0.2.2:8000/api/"`.
- This URL is suitable for accessing a backend running on `localhost:8000` from an Android Emulator. If you are deploying your backend to a different host, or running your app on a physical Android device, you ***must*** update this URL to reflect the correct address of your FastAPI backend.

**Example Adjustments:**
  - **Physical Device:** Replace `10.0.2.2` with the actual IP address of the machine running your FastAPI backend (e.g., `http://192.168.1.X:8000/api/`). Ensure your device and backend machine are on the same network.
  - **Deployed Backend:** If your backend is deployed to a cloud service (e.g., Heroku, AWS), use the public URL provided by that service.

Failure to update this URL will result in network connection errors when the app attempts to communicate with the backend.
