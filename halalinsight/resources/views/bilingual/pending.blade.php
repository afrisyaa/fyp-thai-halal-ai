@extends('bilingual.layout.layoutResult')

@section('content')
    <section class="banner centre grey">
        <span class="tile"><x-bi.icon name="clock" /></span>
        <h2>{{ __('Pending') }}</h2>
        <p>{{ __('This product does not yet have a final verification status. Please wait for further updates.') }}</p>
    </section>
@endsection
