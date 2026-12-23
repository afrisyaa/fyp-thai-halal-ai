@extends('bilingual.layout.layoutLogin')

<title>{{ __('Sign In') }}</title>

@section('style')
@endsection

@section('content')

    <section>
        <h1 style="margin-left: 10%; font-size: 30px;">{{ __('Sign In') }}</h1>
        <h3 style="color: #757575; margin-left: 10%;">{{ __('Access your halal intelligence platform') }}</h3>
        <div class="card-content">

            @if (session('status'))
                <p role="status" style="color: #2D7A5F;">{{ __(session('status')) }}</p>
            @endif

            @if ($errors->any())
                <div role="alert" style="color: #b42318;">
                    @foreach ($errors->all() as $error)
                        <p>{{ __($error) }}</p>
                    @endforeach
                </div>
            @endif

            <form method="POST" action="{{ route('bi.login.store') }}">
                @csrf
                <div class="form-group">
                    <label class="label" for="email">{{ __('Email Address') }}</label>
                    <input type="email" id="email" name="email" value="{{ old('email') }}" autocomplete="email" required>
                </div>
                <div class="form-group">
                    <label class="label" for="password">{{ __('Password') }}</label>
                    <input type="password" id="password" name="password" autocomplete="current-password" required>
                    <div>
                        <input type="checkbox" id="toggle-password">
                        <label for="toggle-password" style="display: inline;">{{ __('Show password') }}</label>
                    </div>
                </div>

                <br>
                <input type="submit" value="{{ __('Sign In') }}">
            </form>
        </div>
        <p style="color: #757575; text-align: center; font-size: 15px;">{{ __('No account yet?') }} <a href="{{ route('bi.register') }}">{{ __('Register here') }}</a></p>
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
