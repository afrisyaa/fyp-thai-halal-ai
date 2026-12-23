@extends('bilingual.layout.layoutLogin')

@section('title', __('Sign Up'))
@section('subtitle', __('Create your halal intelligence platform account'))

@php
    // name, label, input type, autocomplete
    $personal = [
        ['first_name', 'First Name', 'text', 'given-name'],
        ['last_name', 'Last Name', 'text', 'family-name'],
        ['email', 'Email', 'email', 'email'],
        ['phone_number', 'Phone Number', 'text', 'tel'],
        ['password', 'Password', 'password', 'new-password'],
        ['password_confirmation', 'Confirm Password', 'password', 'new-password'],
    ];
    $company = [
        ['company_name', 'Company Name', 'text', 'organization'],
        ['position', 'Position', 'text', 'organization-title'],
        ['company_address', 'Company Address', 'text', 'off'],
        ['business_reg', 'Business Registration Number', 'text', 'off'],
    ];
    $roles = ['distributor' => ['Distributor', 'Business analytics'], 'staff' => ['Staff', 'Halal review']];
@endphp

@section('content')
    <div class="card">
        @include('bilingual.partials.messages')

        <form method="POST" action="{{ route('register.store') }}">
            @csrf
            @foreach (['Personal Information' => $personal, 'Company Information' => $company] as $heading => $fields)
                <h2>{{ __($heading) }}</h2>
                @foreach ($fields as [$name, $label, $type, $autocomplete])
                    <div class="field">
                        <label for="{{ $name }}">{{ __($label) }}</label>
                        <input class="input" type="{{ $type }}" id="{{ $name }}" name="{{ $name }}" @if ($type !== 'password') value="{{ old($name) }}" @endif autocomplete="{{ $autocomplete }}" required>
                    </div>
                @endforeach
            @endforeach

            <h2>{{ __('Role') }}</h2>
            <div class="roles">
                @foreach ($roles as $value => [$label, $text])
                    <label class="role-card">
                        <input type="radio" name="status" value="{{ $value }}" @checked(old('status', 'distributor') === $value) required>
                        <b>{{ __($label) }}</b>
                        <span class="small">{{ __($text) }}</span>
                    </label>
                @endforeach
            </div>
            <button type="submit" class="button wide">{{ __('Register') }}</button>
        </form>
    </div>
    <p class="muted foot">{{ __('Already have an account?') }} <a href="{{ route('bi.login') }}">{{ __('Sign in') }}</a></p>
@endsection
