import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { NgIf, NgFor, DatePipe, DecimalPipe } from '@angular/common';
import { RepairService, RepairRecord } from '../../services/repair';

@Component({
  selector: 'app-repair-list',
  imports: [FormsModule, RouterLink, NgIf, NgFor, DatePipe, DecimalPipe],
  templateUrl: './repair-list.html',
  styleUrl: './repair-list.css',
})
export class RepairList implements OnInit {
  records: RepairRecord[] = [];
  loading = false;
  error = '';
  searchTrailer = '';
  exportMsg = '';

  constructor(private repairService: RepairService) {}

  ngOnInit() {
    this.loadAll();
  }

  loadAll() {
    this.loading = true;
    this.error = '';
    this.repairService.getAllRepairs().subscribe({
      next: (data) => { this.records = data; this.loading = false; },
      error: () => { this.error = 'Could not load records. Is the API running?'; this.loading = false; }
    });
  }

  search() {
    if (!this.searchTrailer.trim()) { this.loadAll(); return; }
    this.loading = true;
    this.error = '';
    this.repairService.searchByTrailer(this.searchTrailer.trim()).subscribe({
      next: (data) => { this.records = data; this.loading = false; },
      error: () => { this.error = 'No records found for that Trailer #.'; this.records = []; this.loading = false; }
    });
  }

  exportJson(trailerNumber: string) {
    this.repairService.exportJson(trailerNumber).subscribe({
      next: (data) => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `repairs_${trailerNumber}.json`;
        a.click();
        URL.revokeObjectURL(url);
      },
      error: () => { this.exportMsg = 'Export failed.'; }
    });
  }

  statusClass(status: string): string {
    return status === 'completed' ? 'badge green' : status === 'in-progress' ? 'badge orange' : 'badge gray';
  }
}
