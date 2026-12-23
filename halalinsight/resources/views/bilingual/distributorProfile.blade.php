@extends('bilingual.layout.layoutApp')

@section('title', __('Profile Settings'))
@section('subtitle', __('Manage your account information and preferences'))

@section('content')
    @include('bilingual.partials.profile', ['role' => 'distributor'])
@endsection
