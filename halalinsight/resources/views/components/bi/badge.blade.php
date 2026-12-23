@props(['status'])
@php
    $status = ucfirst($status);
    [$colour, $icon] = match ($status) {
        'Halal', 'Approved', 'Active' => ['', 'ok'],
        'Doubtful' => ['orange', 'warn'],
        'Verifying' => ['orange', 'clock'],
        'Rejected', 'Non-Halal', 'Non-halal' => ['red', 'x'],
        default => ['grey', 'clock'],
    };
@endphp
<span class="badge {{ $colour }}"><x-bi.icon :name="$icon" />{{ __($status) }}</span>
