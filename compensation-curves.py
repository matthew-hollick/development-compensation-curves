#!/usr/bin/env python3
"""
Generate a black and white film development time vs. temperature chart.
Output: A4-sized PDF with annotations and user notes.
Uses click for CLI control.
"""
import numpy as np
import matplotlib.pyplot as plt
import click
from matplotlib.backends.backend_pdf import PdfPages


@click.command()
@click.option(
    '--t-ref',
    type=float,
    default=9.0,
    show_default=True,
    help='Reference development time in minutes (e.g., 9 min at T_ref)'
)
@click.option(
    '--temp-ref',
    type=float,
    default=20.0,
    show_default=True,
    help='Reference temperature in °C (usually 20°C)'
)
@click.option(
    '--q10-base',
    type=float,
    default=2.0,
    show_default=True,
    help='Temperature coefficient (Q₁₀ base): 2.0 for D-76, ~1.85 for HC-110, ~1.7 for Rodinal'
)
@click.option(
    '--temp-min',
    type=float,
    default=10.0,
    show_default=True,
    help='Minimum temperature for plot range (°C)'
)
@click.option(
    '--temp-max',
    type=float,
    default=30.0,
    show_default=True,
    help='Maximum temperature for plot range (°C)'
)
@click.option(
    '--notes',
    type=str,
    default="",
    help='Optional notes to include on the chart (e.g., developer dilution, agitation method)'
)
@click.option(
    '--output',
    type=str,
    default="development_chart.pdf",
    help='Output PDF filename (default: development_chart.pdf)'
)
@click.option(
    '--desired-temp',
    type=float,
    default=None,
    help='Desired development temperature for which to calculate time (°C)'
)
@click.option(
    '--enable-background',
    is_flag=True,
    default=False,
    help='Enable colored background for safe/unsafe temperature ranges'
)
@click.option(
    '--time-min',
    type=float,
    default=None,
    help='Minimum time for plot range (minutes). If not specified, calculated automatically.'
)
@click.option(
    '--time-max',
    type=float,
    default=None,
    help='Maximum time for plot range (minutes). If not specified, calculated automatically.'
)
@click.option(
    '--extended-help',
    is_flag=True,
    default=False,
    help='Show extended help with formula and references'
)
def plot_development_time(t_ref, temp_ref, q10_base, temp_min, temp_max, notes, output, desired_temp, enable_background, time_min, time_max, extended_help):
    """
    Plot development time vs temperature on an A4-sized PDF with annotations.
    """
    if extended_help:
        click.echo("""
Black & White Film Development Time vs. Temperature Calculator
=============================================================

Formula:
--------
    t = t_ref * (q10_base ^ ((temp_ref - T) / 10))

Where:
    t      = Development time at temperature T
    t_ref  = Reference development time at temp_ref
    T      = Development temperature
    temp_ref = Reference temperature (usually 20°C)
    q10_base = Temperature coefficient (Q₁₀ base)

References:
----------
1.  The Q₁₀ temperature coefficient represents the factor by which the rate of a chemical 
    reaction changes with a 10°C change in temperature.

2.  For black and white film development:
    - D-76 typically has a Q₁₀ of ~2.0
    - HC-110 typically has a Q₁₀ of ~1.85
    - Rodinal typically has a Q₁₀ of ~1.7

3.  This relationship assumes that development time is inversely proportional to the 
    rate of development, which increases exponentially with temperature.

4.  The formula is based on the Arrhenius equation simplified for photographic chemistry.

Standard Usage Examples:
----------------------
1.  For D-76 at 20°C with a reference time of 9 minutes:
    python compensation-curves.py --t-ref 9 --temp-ref 20 --q10-base 2

2.  To calculate time for a specific temperature:
    python compensation-curves.py --t-ref 9 --temp-ref 20 --q10-base 2 --desired-temp 18

3.  To customize the temperature range:
    python compensation-curves.py --t-ref 9 --temp-ref 20 --q10-base 2 --temp-min 15 --temp-max 25
        """.strip())
        return
    # Generate temperature range
    T = np.linspace(temp_min, temp_max, 400)
    """
    Plot development time vs temperature on an A4-sized PDF with annotations.
    """
    # Generate temperature range
    T = np.linspace(temp_min, temp_max, 400)
    t = t_ref * (q10_base ** ((temp_ref - T) / 10))
    
    # Calculate time for desired temperature if provided
    desired_time = None
    if desired_temp is not None:
        desired_time = t_ref * (q10_base ** ((temp_ref - desired_temp) / 10))
    
    # Auto-enable background if reference or desired temperature is outside safe range (16-24°C)
    auto_enable_background = False
    if temp_ref < 16 or temp_ref > 24:
        auto_enable_background = True
    if desired_temp is not None and (desired_temp < 16 or desired_temp > 24):
        auto_enable_background = True
    
    # Use auto-enabled background or user-provided flag
    show_background = enable_background or auto_enable_background

    # A4 size in inches (portrait)
    a4_width = 8.27
    a4_height = 11.69

    # Create figure with A4 size
    fig, ax = plt.subplots(figsize=(a4_width, a4_height))

    # Main plot
    ax.plot(T, t, color='black', linewidth=2, label=f'Q₁₀ Base = {q10_base}')

    # Add background coloring for safe/unsafe temperature ranges (if enabled)
    if show_background:
        # Less predictable range (below safe range)
        if temp_min < 16:
            ax.axvspan(temp_min, 16, ymin=0, ymax=1, alpha=0.1, color='red')
        
        # Safe range
        ax.axvspan(max(temp_min, 16), min(temp_max, 24), ymin=0, ymax=1, alpha=0.1, color='green')
        
        # Less predictable range (above safe range)
        if temp_max > 24:
            ax.axvspan(24, temp_max, ymin=0, ymax=1, alpha=0.1, color='red')
    ax.set_xlabel('Development Temperature (°C)', fontsize=12)
    ax.set_ylabel('Development Time (minutes)', fontsize=12)
    ax.set_title('Black & White Film Development Time vs. Temperature', fontsize=14, fontweight='bold', pad=20)

    # Grid
    ax.grid(True, which='major', linestyle='-', alpha=0.7)
    ax.grid(True, which='minor', linestyle=':', alpha=0.5)
    
    # Set major ticks
    ax.xaxis.set_major_locator(plt.MultipleLocator(1))   # Every degree
    ax.yaxis.set_major_locator(plt.MultipleLocator(1))   # Every minute
    
    # Set minor ticks
    # No minor ticks needed for x-axis since major ticks are every degree
    # No minor ticks needed for y-axis since major ticks are every minute

    # Annotate reference point
    ax.plot(temp_ref, t_ref, 'ro', markersize=6)
    ax.annotate(
        f'Reference: {t_ref} min @ {temp_ref}°C',
        xy=(temp_ref, t_ref),
        xytext=(temp_ref + 1, t_ref * 1.1),
        arrowprops=dict(arrowstyle='->', color='red', lw=1),
        fontsize=10,
        color='darkred',
        bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray", alpha=0.5)
    )

    # Add Q₁₀ info
    ax.text(
        0.02, 0.98,
        f"Q₁₀ Base = {q10_base}",
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.8),
        fontfamily='monospace'
    )

    # Add user notes if provided
    if notes.strip():
        ax.text(
            0.02, 0.02,
            f"Notes: {notes.strip()}",
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment='bottom',
            horizontalalignment='left',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="wheat", alpha=0.8),
            wrap=True,
            fontfamily='sans-serif'
        )
    
    # Mark desired temperature if provided
    if desired_temp is not None and desired_time is not None:
        ax.plot(desired_temp, desired_time, 'go', markersize=8, markeredgecolor='black', markeredgewidth=1)
        ax.annotate(
            f'Desired: {desired_time:.1f} min @ {desired_temp}°C',
            xy=(desired_temp, desired_time),
            xytext=(desired_temp + 1, desired_time * 1.15),
            arrowprops=dict(arrowstyle='->', color='green', lw=1.5),
            fontsize=11,
            color='darkgreen',
            fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.7)
        )

    # Get existing legend handles and labels
    handles, labels = ax.get_legend_handles_labels()
    
    # Add background color entries to legend (if enabled)
    if show_background:
        from matplotlib.patches import Patch
        extra_legend_elements = [Patch(facecolor='green', alpha=0.1, label='Safe range (16-24°C)'),
                                Patch(facecolor='red', alpha=0.1, label='Less predictable')]
        handles.extend(extra_legend_elements)
        labels.extend(['Safe range (16-24°C)', 'Less predictable'])
    
    # Create legend
    ax.legend(handles=handles, labels=labels, loc='upper right', fontsize=9)
    ax.set_xlim(temp_min, temp_max)
    # Set y-axis limits using time-min and time-max if provided, otherwise auto-calculate
    if time_min is not None:
        ax.set_ylim(bottom=time_min)
    else:
        ax.set_ylim(bottom=0)  # Avoid negative time
    if time_max is not None:
        ax.set_ylim(top=time_max)

    # Layout
    plt.tight_layout(rect=[0.05, 0.05, 0.95, 0.95])  # Leave room for notes

    # Save to PDF (A4)
    with PdfPages(output) as pdf:
        pdf.savefig(fig)
        # Add metadata (compatible with matplotlib 3.10.5)
        pdf.infodict()['Author'] = 'B&W Development Calculator'
        pdf.infodict()['Title'] = 'Development Time vs Temperature Chart'
        pdf.infodict()['Subject'] = f'Film development compensation chart using Q₁₀ = {q10_base}'

    click.echo(f"✅ Chart saved to '{output}' (A4 PDF)")
    click.echo(f"   Reference: {t_ref} min at {temp_ref}°C")
    if desired_temp is not None and desired_time is not None:
        click.echo(f"   Desired: {desired_time:.1f} min at {desired_temp}°C")
    if notes:
        click.echo(f"   Notes: {notes}")


if __name__ == '__main__':
    plot_development_time()