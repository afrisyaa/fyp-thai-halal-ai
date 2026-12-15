@extends('layout.layoutLogin')

<title>Register</title>

@section('style')
@endsection

@section('content')
    <section>
        <h1 style="margin-left: 10%; font-size: 30px;">Sign Up</h1>
        <h3 style="color: #757575; margin-left: 10%;">Create your halal intelligence platform account</h3>
        <div class="card-content">
            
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

            <form method="POST" action="{{ route('register.store') }}">
                @csrf
                <h2>Personal Information</h2>
                <div class="form-group">
                    <label class="label" for="first_name">First Name</label>
                    <input type="text" id="first_name" name="first_name" value="{{ old('first_name') }}" autocomplete="name" required>
                </div>
                <div class="form-group">
                    <label class="label" for="last_name">Last Name</label>
                    <input type="text" id="last_name" name="last_name" value="{{ old('last_name') }}" autocomplete="name" required>
                </div>
                <div class="form-group">
                    <label class="label" for="email">Email</label>
                    <input type="email" id="email" name="email" value="{{ old('email') }}" autocomplete="email" required>
                </div>
                <div class="form-group">
                    <label class="label" for="phone_number">Phone Number</label>
                    <input type="text" id="phone_number" name="phone_number" value="{{ old('phone_number') }}" autocomplete="tel" required>
                </div>
                <div class="form-group">
                    <label class="label" for="password">Password</label>
                    <input type="password" id="password" name="password" autocomplete="new-password" required>
                </div>
                <div class="form-group">
                    <label class="label" for="password_confirmation">Confirm Password</label>
                    <input type="password" id="password_confirmation" name="password_confirmation" autocomplete="new-password" required>
                </div>

                <h2>Company Information</h2>
                <div class="form-group">
                    <label class="label" for="company_name">Company Name</label>
                    <input type="text" id="company_name" name="company_name" value="{{ old('company_name') }}" required>
                </div>
                <div class="form-group">
                    <label class="label" for="position">Position</label>
                    <input type="text" id="position" name="position" value="{{ old('position') }}" required>
                </div>
                <div class="form-group">
                    <label class="label" for="company_address">Company Address</label>
                    <input type="text" id="company_address" name="company_address" value="{{ old('company_address') }}" required>
                </div>
                <div class="form-group">
                    <label class="label" for="business_reg">Business Registration Number</label>
                    <input type="text" id="business_reg" name="business_reg" value="{{ old('business_reg') }}" required>
                </div>

                <h2>Role</h2>
                <div class="role">
                    <div class="role-card">
                        <input type="radio" id="status_distributor" name="status" value="distributor" @checked(old('status', 'distributor') === 'distributor') required>
                        <label class="label" for="status_distributor">Distributor</label>
                        <p style="font-size: 12px; color: #757575; margin: 0;">Business analytics</p>
                    </div>
                    <div class="role-card">
                        <input type="radio" id="status_staff" name="status" value="staff" @checked(old('status') === 'staff') required>
                        <label class="label" for="status_staff">Staff</label>
                        <p style="font-size: 12px; color: #757575; margin: 0;">Halal review</p>
                    </div>
                </div>

                <br>
                <input type="submit" value="Register">
            </form>

        </div>
        <p style="color: #757575; text-align: center; font-size: 15px;">Already have an account? <a href="{{ route('login') }}">Sign in</a></p>
    </section>
@endsection