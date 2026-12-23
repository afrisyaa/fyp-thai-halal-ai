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
                width: 40%;
                background: linear-gradient(to top, #16994a, #16a34a);
                padding: 3%;
                border-right: 1px solid #ccc;
                color: white;
                -webkit-text-stroke: 0.25px grey;
            }

            .main-content{
                flex: 1;
                padding: 3%;
            }

            h1{
                margin-bottom: 0;
                font-size: 35px;
            }

            h2{
                font-size: 20px;
            }

            h3{
                font-size: 15px;
                font-weight: normal;
            }

            h4 {
                margin-top: 0;
                color: #ffffff;
                margin-bottom: 10%;
                font-weight: normal;
            }
            
            .card-side {
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                padding: 1%;
                padding-left: 5%;
                padding-right: 5%;
                margin-top: 5%;
                border-radius: 25px;
                background-color: rgba(0, 250, 150, 0.35);
                border: 0.5px solid #f1f1f150;
            }

            .card-content {
                box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                margin-top: 5%;
                margin-left: 10%;
                margin-right: 10%;
                margin-bottom: 5%;
                padding: 1%;
                padding-left: 10%;
                padding-right: 10%;
                background: #FFFFFF;
                border-radius: 25px;
            }

            .role {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
                gap: 12px;
            }

            .role-card {
                position: relative;
                cursor: pointer;
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 5px;
                padding: 15px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                background: #fff;
                text-align: center;
                transition: all .2s ease;
            }

            .role-card input {
                position: absolute;
                opacity: 0;
                inset: 0;
            }

            .role-card:hover {
                border-color: #16a34a;
                transform: translateY(-2px);
            }

            .role-card:has(:checked) {
                border-color: #16994a;
                background: #16a34a50;
            }

            .role-card:has(:focus-visible) {
                outline: 3px solid #16994a;
                outline-offset: 2px;
            }

            form {
                border-radius: 5px;
                background-color: #ffffff;
                padding: 5%;
            }

            label {
                display: block;
                font-size: 14px;
            }

            .label {
                margin-bottom: 5px;
                font-size: 15px;
            }

            input[type=text], input[type=password], input[type=email], select {
                width: 100%;
                padding: 12px;
                margin: 2% 0;
                display: inline-block;
                border: 1px solid #ccc;
                border-radius: 4px;
                box-sizing: border-box;
                margin-bottom: 5%;
                margin-top: 1%;
                background-color: #f0f0f0;
            }

            input[type=submit] {
                width: 100%;
                background-color: #16994a;
                color: white;
                padding: 3%;
                margin: 3% 0;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-weight: bold;
                font-size: 20px;
            }

            input[type=submit]:hover {
                background-color: #16a34a;
            }

        </style>
        <link rel="stylesheet" href="{{ asset('css/responsive.css') }}">
        @yield('style')

    </head>

    <body>
        @include('bilingual.partials.langSwitch')
        <div class="container">
            <aside id="sidebar">
                <h1>HalalInsight</h1>
                <h4>{{ __('Market Intelligence') }}</h4>
                <p style="font-size: 30px; font-weight: bold; margin-bottom: 0">{{ __('AI-Powered Halal Product Market Analysis') }}</p>
                <p style="font-size: 20px; margin-top: 15px; margin-bottom: 50px;">{{ __('Analyze halal compliance and marketability for Malaysian food markets using advance AI agents.') }}</p>
                <div class="card-side">
                    <h2>{{ __('OCR Technology') }}</h2>
                    <h3>{{ __('Extract ingredients from Thai product labels instantly') }}</h3>
                </div>
                <div class="card-side">
                    <h2>{{ __('AI Agent System') }}</h2>
                    <h3>{{ __('Multi-agent analysis for halal compliance verification') }}</h3>
                </div>
                <div class="card-side">
                    <h2>{{ __('Market Intelligence') }}</h2>
                    <h3>{{ __('Real-time Malaysian market analysis and recommendations') }}</h3>
                </div>
            </aside>
            <main class="main-content">
                @yield('content')
            </main>
        </div>
    </body>
    @yield('script')
</html>