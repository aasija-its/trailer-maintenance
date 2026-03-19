import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface RepairRecord {
  record_id?: string;
  trailer_number: string;
  trailer_location: string;
  destination?: string;
  shipment_number?: string;
  carrier?: string;
  current_location?: string;
  driver_name?: string;
  driver_phone?: string;
  repair_description: string;
  parts_used?: string;
  mechanic?: string;
  cost?: number;
  status?: string;
  notes?: string;
  repair_date?: string;
}

@Injectable({ providedIn: 'root' })
export class RepairService {
  private api = 'https://trailer-api.bravemeadow-8b2b92d6.eastus.azurecontainerapps.io';

  constructor(private http: HttpClient) {}

  createRepair(record: RepairRecord): Observable<RepairRecord> {
    return this.http.post<RepairRecord>(`${this.api}/repairs`, record);
  }

  getAllRepairs(): Observable<RepairRecord[]> {
    return this.http.get<RepairRecord[]>(`${this.api}/repairs`);
  }

  searchByTrailer(trailerNumber: string): Observable<RepairRecord[]> {
    return this.http.get<RepairRecord[]>(`${this.api}/repairs/search/${trailerNumber}`);
  }

  exportJson(trailerNumber: string): Observable<RepairRecord[]> {
    return this.http.get<RepairRecord[]>(`${this.api}/repairs/${trailerNumber}/export`);
  }
}
