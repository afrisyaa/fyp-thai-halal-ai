<!DOCTYPE html>
<html lang="{{ app()->getLocale() }}">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body{
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 0;
                display: flex;
                flex-direction: column;
                min-height: 100vh;
                background-color: #FAF8F3;
            }

            .container{
                display: flex;
                flex: 1;
            }

            #sidebar{
                width: 20%;
                background-color: #ffffff;
                padding: 1%;
                border-right: 1px solid #ccc;
            }

            #sidebar.hidden{
                transform: translateX(-100%);
                display: none;
            }

            #menu-toggle{
                background-color: #ffffff;
                color: #000000;
                font-weight: bold;
                padding: 3%;
                padding-left: 1%;
                padding-right: 1%;
                border-radius: 0;
            }

            .main-content{
                flex: 1;
                padding: 3%;
            }

            footer{
                background: linear-gradient(to top, #16774a, #16a34a);
                color: white;
                text-align: center;
                padding: 1% 0;
                position: relative;
                bottom: 0;
                width: 100%;
            }

            h1{
                margin-bottom: 0;
            }
            
            h3 {
                margin-top: 0;
                -webkit-text-stroke: 0.25px #2D7A5F;
                border-bottom: 1px solid #ccc;
                padding-bottom: 5%;
                margin-bottom: 10%;
            }

            h5 {
                border-bottom: 1px solid #ccc;
                padding-bottom: 5%;
                margin-bottom: 10%;
            }

            .card-container {
                display: flex;
                gap: 10%;
                margin-bottom: 3%;
            }

            .card-container2 {
                display: flex;
                flex-direction: column;
                gap: 5%;
                margin-top: 2%;
                margin-bottom: 3%;
                width: 50%;
            }

            .card-container3 {
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 5%;
                margin-top: 2%;
                margin-bottom: 3%;  
                align-items: start;
            }

            .card-container4 {
                display: flex;
                flex-direction: column;
                gap: 5%;
                margin-top: 2%;
                margin-bottom: 3%;
            }

            .card{
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 2%;
                padding-left: 5%;
                padding-right: 5%;
                margin-top: 3%;
                flex: 1;
                text-align: center;
                border-radius: 25px;
                background-color: #FFFFFF;
            }

            .card2{
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 2%;
                padding-left: 2rem;
                padding-right: 2rem;
                margin-top: 3%;
                flex: 1;
                border-radius: 25px;
                background-color: #FFFFFF;
            }

            .card-approve{
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 2%;
                padding-left: 2rem;
                padding-right: 2rem;
                padding-top: 3%;
                padding-bottom: 3%;
                margin-top: 3%;
                margin-bottom: 1%;
                flex: 1;
                border-radius: 25px;
                background-color: rgba(0, 250, 150, 0.67);
                color: #16504a;
                font-weight: bold;
            }

            .card-reject{
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 2%;
                padding-left: 2rem;
                padding-right: 2rem;
                padding-top: 3%;
                padding-bottom: 3%;
                margin-top: 3%;
                margin-bottom: 1%;
                flex: 1;
                border-radius: 25px;
                background-color: rgba(250, 0, 0, 0.67);
                color: #550000;
                font-weight: bold;
            }

            .nav {
                background-color: #fff;
                border: 0 solid #e2e8f0;
                border-radius: 15px;
                box-sizing: border-box;
                color: #555;
                cursor: pointer;
                display: inline-block;
                font-size: 18px;
                font-weight: 600;
                line-height: 1;
                padding: 1rem 1.6rem;
                text-align: left;
                text-decoration: none #0d172a solid;
                text-decoration-thickness: auto;
                transition: all .1s cubic-bezier(.4, 0, .2, 1);
                box-shadow: 0px 1px 2px rgba(166, 175, 195, 0.25);
                user-select: none;
                -webkit-user-select: none;
                touch-action: manipulation;
                width: 100%;
                height: 50px;
                margin-top: 2%;
                margin-bottom: 2%;
            }

            .nav:hover {
                background-color: rgb(22, 163, 74);
                color: #fff;
            }

            .nav-back {
                color: #555;
                font-size: 15px;
                text-decoration: none;
                font-weight: 900;
            }

            textarea, input[type=text],[type=email],[type=password] {
                width: 100%;
                padding: 15px;
                margin: 2% 0;
                display: inline-block;
                border: 1px solid #000;
                border-radius: 4px;
                box-sizing: border-box;
                margin-top: 0%;
                margin-bottom: 1%;
                font-size: 15px;
                background-color: #f0f0f0;
            }

            .download {
                width: 33%;
                background-color: #16994a;
                color: #fff;
                padding: 2%;
                margin: auto;
                border: none;
                border-radius: 25px;
                cursor: pointer;
                font-weight: bold;
                font-size: 20px;
                text-align: center;
                text-decoration: none;
            }

            .download:hover {
                background-color: rgb(22, 163, 74);
                color: #fff;
            }

            .logout {
                background-color: #fff;
                border: 0 solid #e2e8f0;
                border-radius: 15px;
                box-sizing: border-box;
                color: #555;
                cursor: pointer;
                display: inline-block;
                font-size: 18px;
                font-weight: 600;
                line-height: 1;
                padding: 1rem 1.6rem;
                text-align: left;
                text-decoration: none #0d172a solid;
                text-decoration-thickness: auto;
                transition: all .1s cubic-bezier(.4, 0, .2, 1);
                box-shadow: 0px 1px 2px rgba(166, 175, 195, 0.25);
                user-select: none;
                -webkit-user-select: none;
                touch-action: manipulation;
                width: 100%;
                height: 50px;
                margin-top: 2%;
                margin-bottom: 2%;
            }

            .logout:hover {
                background-color: #F22222;
                color: #fff;
            }

            @media (min-width: 768px) {
                .logout {
                    font-size: 17px;
                }

                .nav {
                    font-size: 17px;
                }
            }

            table {
                border-collapse: collapse;
                width: 100%;
            }

            td, th {
                text-align: left;
                padding: 7px;
            }

            th {
                font-size: 17px;
            }

            td {
                font-size: 15px;
                color: #575757;
            }

            tr:nth-child(even) {
                background-color: #eeeeee;
            }

            button {
                background-color: #16994a;
                color: white;
                padding: 5%;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-size: 13px;
            }

            button:hover {
                background-color: #16a34a;
            }

            .product-details {
                display: grid;
                grid-template-columns: max-content 1fr;
                gap: 12px 24px;
                margin: 0;
            }

            .product-details dt {
                font-weight: bold;
            }

            .product-details dd {
                margin: 0;
            }

            .ingredient-image {
                display: block;
                max-width: 100%;
                max-height: 600px;
                object-fit: contain;
                margin: auto;
            }

            button[value="Approved"] {
                width: 100%;
                background-color: #16994a;
                color: white;
                padding: 3%;
                margin: 1% 0;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: bold;
                font-size: 15px;
            }

            button[value="Approved"]:hover {
                background-color: #16a34a;
            }

            button[value="Rejected"] {
                width: 100%;
                background-color: #F22222;
                color: white;
                padding: 3%;
                margin: 1% 0;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: bold;
                font-size: 15px;
            }

            button[value="Rejected"]:hover {
                background-color: #F24422;
            }

            .review-button {
                display: inline-block;
                padding: 8px 12px;
                border-radius: 10px;
                background-color: #16994a;
                color: #fff;
                font-size: 13px;
                text-decoration: none;
            }

            .review-button:hover {
                background-color: #16a34a;
            }

            #weekly-progress {
                margin-top: 1%;
                margin-bottom: 3%;
                width: 100%;
                height: 20px;
                -webkit-appearance: none;
                appearance: none;
            }

            #weekly-progress::-webkit-progress-bar {
                background-color: #d0d0d0;
                border-radius: 5px;
            }

            #weekly-progress::-webkit-progress-value {
                background-color: #16a34a;
                border-radius: 5px;
            }
        </style>
        <link rel="stylesheet" href="{{ asset('css/responsive.css') }}">
        @yield('style')

    </head>

    <body>
        @include('bilingual.partials.langSwitch')
        <div class="container">
            <button id="menu-toggle" aria-label="Toggle sidebar">☰</button>
            <aside id="sidebar">
                <h1 style="color: #1A3A2E;">HalalInsight</h1>
                <h3>{{ __('Staff') }}</h3>
                <a href="{{ route('bi.staff.dashboard') }}" class="nav {{ request()->routeIs('bi.staff.dashboard') ? 'active' : '' }}">{{ __('Dashboard') }}</a><br>
                <a href="{{ route('bi.staff.verification-queue') }}" class="nav {{ request()->routeIs('bi.staff.verification-queue*') ? 'active' : '' }}">{{ __('Verification Queue') }}</a><br>
                <a href="{{ route('bi.staff.reviewed-products') }}" class="nav {{ request()->routeIs('bi.staff.reviewed-products') ? 'active' : '' }}">{{ __('Reviewed Products') }}</a>
                <h5></h5>
                <a href="{{ route('bi.staff.profile') }}" class="nav {{ request()->routeIs('bi.staff.profile') ? 'active' : '' }}">{{ __('Profile') }}</a><br>
                <form method="POST" action="{{ route('logout') }}">
                    @csrf
                    <button type="submit" class="logout">{{ __('Logout') }}</button>
                </form>
            </aside>
            <main class="main-content">
                @yield('content')
            </main>
        </div>

        <footer>
            <p>&copy; 2026 HalalInsight. {{ __('All rights reserved.') }}</p>
        </footer>
    </body>

    <script>
        const toggleBtn = document.getElementById('menu-toggle');
        const sidebar = document.getElementById('sidebar');

        toggleBtn.addEventListener('click', () => {
        sidebar.classList.toggle('hidden');
        });
    </script>
    @include('bilingual.partials.productNames')
    @yield('script')
</html>