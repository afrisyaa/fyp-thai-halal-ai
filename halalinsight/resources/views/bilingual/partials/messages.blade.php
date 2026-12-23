{{-- Saved message and form errors --}}
@if (session('status'))
    <p class="alert success" role="status">{{ __(session('status')) }}</p>
@endif
@if ($errors->any())
    <div class="alert" role="alert">
        @foreach ($errors->all() as $error)
            <p>{{ __($error) }}</p>
        @endforeach
    </div>
@endif
