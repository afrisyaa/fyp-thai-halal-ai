@extends('layout.layoutAdmin')

<title>Dashboard - Admin</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    <section>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-family: 'Brush Script MT', cursive;">Welcome back, {{ Auth::user()->first_name }}!</p>
        <br><br>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Dashboard</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage database and datasets</p>
        
        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="padding: 0;">
                <h2>Database</h2>
            </div>
        </div>

        <div class="card-container">
            <div class="card" style="background-color: #F9F9F9; margin-top: 1%;">
                <h2>{{ $userTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Total user registered</p>
            </div>
            <div class="card" style="background-color: #F9F9F9; margin-top: 1%;">
                <h2>{{ $productTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Total product uploaded</p>
            </div>
        </div>

        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="padding: 0;">
                <h2>Dataset</h2>
            </div>
        </div>

        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="background-color: #F9F9F9; margin-top: 1%;">
                <h2>{{ $halalTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Halal dataset</p>
            </div>
            <div class="card" style="background-color: #F9F9F9; margin-top: 1%;">
                <h2>{{ $ecodeTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Ecode dataset</p>
            </div>
        </div>
        <div class="card-container">
            <div class="card" style="background-color: #F9F9F9;">
                <h2>{{ $itemTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Item dataset</p>
            </div>
            <div class="card" style="background-color: #F9F9F9;">
                <h2>{{ $reviewTotal }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Review dataset</p>
            </div>
        </div>
    </section>
@endsection