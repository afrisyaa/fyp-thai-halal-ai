@extends('bilingual.layout.layoutLogin')

@section('title', __('Sign In'))
@section('subtitle', __('Access your halal intelligence platform'))

@section('content')
    <div class="card">
        @include('bilingual.partials.messages')

        <form method="POST" action="{{ route('bi.login.store') }}">
            @csrf
            <div class="field">
                <label for="email">{{ __('Email Address') }}</label>
                <input class="input" type="email" id="email" name="email" value="{{ old('email') }}" autocomplete="email" required>
            </div>
            <div class="field">
                <label for="password">{{ __('Password') }}</label>
                <input class="input" type="password" id="password" name="password" autocomplete="current-password" required>
            </div>
            <label class="check"><input type="checkbox" id="toggle-password">{{ __('Show password') }}</label>
            <button type="submit" class="button wide">{{ __('Sign In') }}</button>
        </form>
    </div>
    <p class="muted foot">{{ __('No account yet?') }} <a href="{{ route('bi.register') }}">{{ __('Register here') }}</a></p>
@endsection

@section('script')
    <script>
        document.getElementById('toggle-password').addEventListener('change', (event) => {
            document.getElementById('password').type = event.target.checked ? 'text' : 'password';
        });
    </script>
@endsection
