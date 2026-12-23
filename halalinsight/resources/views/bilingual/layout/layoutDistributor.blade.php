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
                gap: 5%;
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

            .card{
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 2%;
                padding-left: 2%;
                padding-right: 2%;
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

            input[type=text],[type=email],[type=password] {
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

            input[type=submit] {
                width: 75%;
                background-color: #16994a;
                color: white;
                padding: 2%;
                margin: 1% 0;
                border: none;
                border-radius: 25px;
                cursor: pointer;
                font-weight: bold;
                font-size: 20px;
            }

            input[type=submit]:hover {
                background-color: #16a34a;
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
                .nav {
                    font-size: 17px;
                }

                .logout {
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

            .ingredient-image {
                display: block;
                max-width: 100%;
                max-height: 600px;
                object-fit: contain;
                margin: auto;
            }

            .product-details {
                display: grid;
                grid-template-columns: max-content max-content;
                justify-content: center;
                align-items: center;
                gap: 8px 16px;
            }

            .product-details dt {
                font-weight: bold;
                font-size: 17px;
            }

            .product-details dd {
                margin: 0;
                font-size: 17px;
            }

            .product-details2 {
                display: grid;
                grid-template-columns: max-content max-content;
                align-items: center;
                gap: 25rem;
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

            button.verified {
                background-color: #ff8400;
                color: white;
                padding: 1%;
                padding-left: 3%;
                padding-right: 3%;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-size: 13px;
            }

            button.verified:hover {
                background-color: #ff9900;
            }

            form {
                margin: 0;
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
                <h1 style="color: #1A3A2E; font-size: 25px;">HalalInsight</h1>
                <h3 style="color: #666; font-size: 15px; font-weight: normal;">{{ __('Distributor') }}</h3>
                <a href="{{ route('bi.distributor.dashboard') }}" class="nav {{ request()->routeIs('bi.distributor.dashboard') ? 'active' : '' }}">{{ __('Dashboard') }}</a><br>
                <a href="{{ route('bi.distributor.upload-product') }}" class="nav {{ request()->routeIs('bi.distributor.upload-product') ? 'active' : '' }}">{{ __('Upload Product') }}</a><br>
                <a href="{{ route('bi.distributor.analysis-history') }}" class="nav {{ request()->routeIs('bi.distributor.analysis-history*') ? 'active' : '' }}">{{ __('Analysis History') }}</a><br>
                <h5></h5>
                <a href="{{ route('bi.distributor.profile') }}" class="nav {{ request()->routeIs('bi.distributor.profile') ? 'active' : '' }}">{{ __('Profile') }}</a><br>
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
    @yield('script')
</html>