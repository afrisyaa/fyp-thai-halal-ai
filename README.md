Follow these steps to run HalalInsight

1. Local environment setup
   - Install and setup [Xampp](https://www.apachefriends.org/download.html)
   - Install and setup [Composer](https://getcomposer.org/download/)
   - Install and setup [VS Code](https://code.visualstudio.com/download)

   Here is the reference video for installation guide: https://www.youtube.com/watch?v=_c5kiRR8_FI&list=PLWiQT7FWaG1jG8RQq1dFiSE7O-g9HQuYE&index=3
<br>

2. Clone Github
   - Open folder in VS Code
   - Select this directory: C:\xampp\htdocs
   - Clone this Github in the selected directory
   - The file must be in this directory: C:\xampp\htdocs\fyp-thai-halal-ai
<br>

3. MySQL database setup
   - Open XAMPP control panel, click Start on MySQL, click Admin
   - Go to export at the top bar menu
   - Export halalinsight.sql
<br>

4. Run the system
   - Open XAMPP Control Panel and click Start on Apache and MySQL
   - Open halalinsight folder in VS Code: C:\xampp\htdocs\fyp-thai-halal-ai\halalinsight
   - Open 3 terminals
     - 1st Terminal:
       - php artisan serve
     - 2nd Terminal:
       - php artisan queue:work
     - 3rd Terminal:
       - cd C:\xampp\htdocs\fyp-thai-halal-ai\halalinsight\ai-service
       - py -m uvicorn app:app --host 127.0.0.1 --port 8001
   - Open http://127.0.0.1:8000/login in browser
   - To access administrator role:
      - Email: admin@gmail.com
      - Password: Admin123
