@extends('layout.layoutDistributor')

<title>Profile - Distributor</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Profile Settings</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">Manage your account information and preferences</p>
    
        <div class="card-container">
            <div class="card2">
                @if (session('status'))
                    <p role="status" style="color: #16994a;">{{ session('status') }}</p>
                @endif
                <h2>{{ Auth::user()->first_name }}</h2>
                <p style="color: #757575; font-size: 17px;">Distributor</p>
                <hr>
                <p style="font-size: 17px; margin-top: 10%; margin-bottom: 0;">ID Number:</p>
                <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->id }}</p>
                <p style="font-size: 17px; margin-bottom: 0;">Member Since:</p>
                <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->created_at->format('d/m/Y') }}</p>
                <p style="font-size: 17px; margin-bottom: 0;">Account Status:</p>
                <p style="color: #16994a; font-size: 15px; margin-top: 1%; margin-bottom: 1%;">Active</p>
                <p style="color: #757575; font-size: 15px; margin-top: 0;">Last updated on {{ Auth::user()->updated_at->format('d/m/Y') }}</p>
            </div>

            <div class="card-container2">
                <div class="card2">
                    <div class="profile-heading">
                        <h2 style="margin-bottom: 5%; font-size: 21px;">Personal Information</h2>
                    </div>
                    <p style="font-size: 17px; margin-bottom: 0; margin-top: 0;">Full Name</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->first_name }} {{ Auth::user()->last_name }}</p>
                    
                    <p style="font-size: 17px; margin-bottom: 0;">Phone Number</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->phone_number }}</p>

                    <p style="font-size: 17px; margin-bottom: 0;">Email Address</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->email }}</p>

                    <p style="font-size: 17px; margin-bottom: 0;">Position</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->position }}</p>

                    <details class="profile-edit" @if($errors->any()) open @endif>
                        <summary class="profile-edit-button">Edit</summary>
                        <form method="POST" action="{{ route('distributor.profile.update') }}">
                            @csrf
                            @method('PATCH')
                            <input type="hidden" name="section" value="personal">
                            @if ($errors->any())
                                <div role="alert" style="color: #b42318;">
                                    <p>Please correct the following errors:</p>
                                    <ul>
                                        @foreach ($errors->all() as $error)
                                            <li>{{ $error }}</li>
                                        @endforeach
                                    </ul>
                                </div>
                            @endif
                            <div class="profile-edit-fields">
                                <label for="first_name">First Name
                                    <input id="first_name" name="first_name" type="text" value="{{ old('first_name', Auth::user()->first_name) }}" maxlength="255" required>
                                </label>
                                <label for="last_name">Last Name
                                    <input id="last_name" name="last_name" type="text" value="{{ old('last_name', Auth::user()->last_name) }}" maxlength="255" required>
                                </label>
                                <label for="phone_number">Phone Number
                                    <input id="phone_number" name="phone_number" type="text" value="{{ old('phone_number', Auth::user()->phone_number) }}" maxlength="30">
                                </label>
                                <label for="email">Email Address
                                    <input id="email" name="email" type="email" value="{{ old('email', Auth::user()->email) }}" maxlength="255" required>
                                </label>
                                <label for="position">Position
                                    <input id="position" name="position" type="text" value="{{ old('position', Auth::user()->position) }}" maxlength="255">
                                </label>
                            </div>
                            <button class="profile-save-button" type="submit">Save Changes</button>
                        </form>
                    </details>
                </div>

                <div class="card2">
                    <h2 style="margin-bottom: 5%; font-size: 21px;">Company Information</h2>
                    <p style="font-size: 17px; margin-bottom: 0;">Company Name</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->company_name }}</p>

                    <p style="font-size: 17px; margin-bottom: 0;">Address</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->company_address }}</p>

                    <p style="font-size: 17px; margin-bottom: 0;">Registration Number</p>
                    <p style="color: #757575; font-size: 15px; margin-top: 1%;">{{ Auth::user()->business_reg }}</p>

                    <details class="profile-edit" @if($errors->any()) open @endif>
                        <summary class="profile-edit-button">Edit</summary>
                        <form method="POST" action="{{ route('distributor.profile.update') }}">
                            @csrf
                            @method('PATCH')
                            <input type="hidden" name="section" value="company">
                            @if ($errors->any())
                                <div role="alert" style="color: #b42318;">
                                    <p>Please correct the following errors:</p>
                                    <ul>
                                        @foreach ($errors->all() as $error)
                                            <li>{{ $error }}</li>
                                        @endforeach
                                    </ul>
                                </div>
                            @endif
                            <div class="profile-edit-fields">
                                <label for="company_name">Company Name
                                    <input id="company_name" name="company_name" type="text" value="{{ old('company_name', Auth::user()->company_name) }}" maxlength="255" required>
                                </label>
                                <label for="company_address">Address
                                    <input id="company_address" name="company_address" type="text" value="{{ old('company_address', Auth::user()->company_address) }}" maxlength="255" required>
                                </label>
                                <label for="business_reg">Registration Number
                                    <input id="business_reg" name="business_reg" type="text" value="{{ old('business_reg', Auth::user()->business_reg) }}" maxlength="255" required>
                                </label>
                            </div>
                            <button class="profile-save-button" type="submit">Save Changes</button>
                        </form>
                    </details>
                </div>
            </div>
        </div>
    </section>
@endsection