@extends('layout.layoutLogin')

<title>Sign In</title>

@section('style')
@endsection

@section('content')

    <section>
        <h1 style="margin-left: 10%; font-size: 30px;">Sign In</h1>
        <h3 style="color: #757575; margin-left: 10%;">Access your halal intelligence platform</h3>
        <div class="card-content">

            @if (session('status'))
                <p role="status" style="color: #2D7A5F;">{{ session('status') }}</p>
            @endif

            @if ($errors->any())
                <div role="alert" style="color: #b42318;">
                    @foreach ($errors->all() as $error)
                        <p>{{ $error }}</p>
                    @endforeach
                </div>
            @endif

            <form method="POST" action="{{ route('login.store') }}">
                @csrf
                <div class="form-group">
                    <label class="label" for="email">Email Address</label>
                    <input type="email" id="email" name="email" value="{{ old('email') }}" autocomplete="email" required>
                </div>
                <div class="form-group">
                    <label class="label" for="password">Password</label>
                    <input type="password" id="password" name="password" autocomplete="current-password" required>
                    <div>
                        <input type="checkbox" id="toggle-password">
                        <label for="toggle-password" style="display: inline;">Show password</label>
                    </div>
                </div>
                
                <br>
                <input type="submit" value="Sign In">
            </form>
        </div>
        <p style="color: #757575; text-align: center; font-size: 15px;">No account yet? <a href="register">Register here</a></p>
    </section>
@endsection

@section('script')
    <script>
        const passwordInput = document.getElementById('password');
        const passwordToggle = document.getElementById('toggle-password');

        passwordToggle.addEventListener('change', () => {
            passwordInput.type = passwordToggle.checked ? 'text' : 'password';
        });
    </script>
@endsection