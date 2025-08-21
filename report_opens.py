#!/usr/bin/env python3
"""
Email Open Tracking Report Generator

Usage:
    python report_opens.py [--campaign N] [--email EMAIL] [--days N]

Options:
    --campaign N    Filter by campaign index
    --email EMAIL   Filter by specific email address
    --days N        Show data from last N days
    --help          Show this help message
"""

import os
import sqlite3
import argparse
from datetime import datetime, timedelta
from dotenv import load_dotenv
import sys

# Load environment variables
load_dotenv()

def get_db_connection():
    """Create and return a database connection"""
    db_path = os.getenv("TRACKING_DB")
    if not db_path:
        print("Error: TRACKING_DB environment variable not set")
        sys.exit(1)
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        sys.exit(1)

def print_summary_stats(conn, campaign_idx=None, email=None, days=None):
    """Print summary statistics"""
    print("=" * 60)
    print("EMAIL OPEN TRACKING REPORT")
    print("=" * 60)
    
    # Build WHERE clause
    where_conditions = []
    params = []
    
    if campaign_idx is not None:
        where_conditions.append("campaign_idx = ?")
        params.append(campaign_idx)
    
    if email:
        where_conditions.append("email = ?")
        params.append(email)
    
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        where_conditions.append("created_at >= ?")
        params.append(cutoff_date.isoformat())
    
    where_clause = ""
    if where_conditions:
        where_clause = "WHERE " + " AND ".join(where_conditions)
    
    try:
        cursor = conn.cursor()
        
        # Total opens
        cursor.execute(f"SELECT COUNT(*) as total FROM opens {where_clause}", params)
        total_opens = cursor.fetchone()["total"]
        
        # Unique emails
        cursor.execute(f"SELECT COUNT(DISTINCT email) as unique_emails FROM opens {where_clause}", params)
        unique_emails = cursor.fetchone()["unique_emails"]
        
        # First and last open
        cursor.execute(f"SELECT MIN(created_at) as first_open, MAX(created_at) as last_open FROM opens {where_clause}", params)
        time_range = cursor.fetchone()
        first_open = time_range["first_open"]
        last_open = time_range["last_open"]
        
        print(f"Total Opens: {total_opens:,}")
        print(f"Unique Emails: {unique_emails:,}")
        if first_open:
            print(f"First Open: {first_open}")
        if last_open:
            print(f"Last Open: {last_open}")
        
        print()
        
        # Campaign breakdown
        if campaign_idx is None:
            print("Opens by Campaign:")
            print("-" * 30)
            cursor.execute(f"""
                SELECT campaign_idx, COUNT(*) as opens, COUNT(DISTINCT email) as unique_emails
                FROM opens {where_clause}
                GROUP BY campaign_idx
                ORDER BY campaign_idx
            """, params)
            
            for row in cursor.fetchall():
                campaign = row["campaign_idx"] if row["campaign_idx"] else "No Campaign"
                print(f"Campaign {campaign}: {row['opens']:,} opens ({row['unique_emails']:,} unique)")
        
        # Recent activity
        print("\nRecent Activity (Last 24 hours):")
        print("-" * 40)
        yesterday = datetime.now() - timedelta(days=1)
        cursor.execute(f"""
            SELECT DATE(created_at) as date, COUNT(*) as opens
            FROM opens {where_clause} AND created_at >= ?
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        """, params + [yesterday.isoformat()])
        
        for row in cursor.fetchall():
            print(f"{row['date']}: {row['opens']:,} opens")
        
        # Top IPs (for debugging)
        print("\nTop IP Addresses (Last 7 days):")
        print("-" * 40)
        week_ago = datetime.now() - timedelta(days=7)
        cursor.execute(f"""
            SELECT ip, COUNT(*) as opens
            FROM opens {where_clause} AND created_at >= ?
            GROUP BY ip
            ORDER BY opens DESC
            LIMIT 10
        """, params + [week_ago.isoformat()])
        
        for row in cursor.fetchall():
            ip = row["ip"] if row["ip"] else "Unknown"
            print(f"{ip}: {row['opens']:,} opens")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return

def main():
    parser = argparse.ArgumentParser(description="Generate email open tracking reports")
    parser.add_argument("--campaign", type=int, help="Filter by campaign index")
    parser.add_argument("--email", help="Filter by specific email address")
    parser.add_argument("--days", type=int, help="Show data from last N days")
    
    args = parser.parse_args()
    
    # Connect to database
    conn = get_db_connection()
    
    try:
        # Print summary statistics
        print_summary_stats(conn, args.campaign, args.email, args.days)
        
        # Print filter info
        if args.campaign or args.email or args.days:
            print("\nFilters Applied:")
            if args.campaign:
                print(f"  Campaign: {args.campaign}")
            if args.email:
                print(f"  Email: {args.email}")
            if args.days:
                print(f"  Last {args.days} days")
    
    finally:
        conn.close()

if __name__ == "__main__":
    main()
