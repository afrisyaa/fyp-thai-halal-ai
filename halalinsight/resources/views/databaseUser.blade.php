@extends('layout.layoutAdmin')

@section('title', 'Users')
@section('subtitle', 'Manage halal officer and distributor accounts')
@section('action')
    <x-bi.search label="Search name, email or company" />
@endsection

@section('content')
    <div class="stack">
        <section class="card">
            <div class="card-head">
                <h2>Halal officers</h2>
                <span class="badge grey">{{ $staffTable->count() }} accounts</span>
            </div>
            @if ($staffTable->isEmpty())
                <p class="empty">No accounts found.</p>
            @else
                <div class="table-wrap"><table>
                    <tr><th>Name</th><th>Company</th><th>Phone</th><th>Approved</th><th>Rejected</th><th></th></tr>
                    @foreach ($staffTable as $user)
                        <tr>
                            <td>
                                <span class="person">
                                    <i>{{ mb_strtoupper(mb_substr($user->first_name, 0, 1).mb_substr($user->last_name, 0, 1)) }}</i>
                                    <span>{{ $user->first_name }} {{ $user->last_name }}<small>{{ $user->email }}</small></span>
                                </span>
                            </td>
                            <td>{{ $user->company_name ?? '-' }}</td>
                            <td class="nowrap">{{ $user->phone_number ?? '-' }}</td>
                            <td>{{ $user->approved_products }}</td>
                            <td>{{ $user->rejected_products }}</td>
                            <td class="end"><a class="button line table" href="{{ route('admin.database-user.edit', $user) }}"><x-bi.icon name="edit" />Edit</a></td>
                        </tr>
                    @endforeach
                </table></div>
            @endif
        </section>

        <section class="card">
            <div class="card-head">
                <h2>Distributors</h2>
                <span class="badge grey">{{ $distributorTable->count() }} accounts</span>
            </div>
            @if ($distributorTable->isEmpty())
                <p class="empty">No accounts found.</p>
            @else
                <div class="table-wrap"><table>
                    <tr><th>Name</th><th>Company</th><th>Phone</th><th>Business Reg. No.</th><th></th></tr>
                    @foreach ($distributorTable as $user)
                        <tr>
                            <td>
                                <span class="person">
                                    <i>{{ mb_strtoupper(mb_substr($user->first_name, 0, 1).mb_substr($user->last_name, 0, 1)) }}</i>
                                    <span>{{ $user->first_name }} {{ $user->last_name }}<small>{{ $user->email }}</small></span>
                                </span>
                            </td>
                            <td>{{ $user->company_name ?? '-' }}</td>
                            <td class="nowrap">{{ $user->phone_number ?? '-' }}</td>
                            <td>{{ $user->business_reg ?? '-' }}</td>
                            <td class="end"><a class="button line table" href="{{ route('admin.database-user.edit', $user) }}"><x-bi.icon name="edit" />Edit</a></td>
                        </tr>
                    @endforeach
                </table></div>
            @endif
        </section>
    </div>
@endsection
