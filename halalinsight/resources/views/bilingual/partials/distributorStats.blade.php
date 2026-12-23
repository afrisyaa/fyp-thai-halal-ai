<div class="stats">
    <x-bi.stat icon="box" :number="$totalSubmitted" :label="__('Total Submitted')" />
    <x-bi.stat icon="ok" :number="$totalApproved" :label="__('Approved Products')" />
    <x-bi.stat icon="warn" colour="orange" :number="$totalDoubtful" :label="__('Doubtful Products')" />
    <x-bi.stat icon="clock" colour="orange" :number="$totalVerifying" :label="__('Under Review')" />
    <x-bi.stat icon="x" colour="red" :number="$totalRejected" :label="__('Rejected Products')" />
</div>
