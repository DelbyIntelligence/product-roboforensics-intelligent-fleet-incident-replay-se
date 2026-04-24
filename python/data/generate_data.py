"""
Generate synthetic incident data for training RoboForensics model.

Creates realistic robot incident logs with:
- Time series sensor data (velocity, acceleration, motor currents, etc.)
- Event types (collision, software error, hardware failure, etc.)
- Anomaly labels
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List
import numpy as np
from tqdm import tqdm


# Incident event types
EVENT_TYPES = {
    0: "collision",
    1: "software_error",
    2: "hardware_failure",
    3: "network_timeout",
    4: "battery_critical",
    5: "motor_overheating",
    6: "sensor_malfunction",
    7: "navigation_failure",
    8: "payload_drop",
    9: "emergency_stop"
}


def generate_normal_trajectory(seq_len: int, input_dim: int) -> np.ndarray:
    """Generate normal robot operation sensor data."""

    # Base signal
    t = np.linspace(0, 10, seq_len)

    # Initialize sensor array
    sensor_data = np.zeros((seq_len, input_dim))

    # Velocity (x, y, z)
    sensor_data[:, 0] = 0.5 + 0.2 * np.sin(2 * np.pi * 0.5 * t) + 0.05 * np.random.randn(seq_len)
    sensor_data[:, 1] = 0.3 + 0.15 * np.cos(2 * np.pi * 0.3 * t) + 0.05 * np.random.randn(seq_len)
    sensor_data[:, 2] = 0.1 * np.random.randn(seq_len)

    # Acceleration (x, y, z)
    sensor_data[:, 3] = np.gradient(sensor_data[:, 0]) + 0.02 * np.random.randn(seq_len)
    sensor_data[:, 4] = np.gradient(sensor_data[:, 1]) + 0.02 * np.random.randn(seq_len)
    sensor_data[:, 5] = np.gradient(sensor_data[:, 2]) + 0.02 * np.random.randn(seq_len)

    # Motor currents (4 motors)
    for i in range(4):
        base_current = 2.0 + 0.5 * np.random.randn()
        sensor_data[:, 6 + i] = base_current + 0.3 * np.sin(2 * np.pi * 1.5 * t) + 0.1 * np.random.randn(seq_len)

    # Temperature sensors (motors and battery)
    for i in range(5):
        base_temp = 35.0 + 2.0 * np.random.randn()
        sensor_data[:, 10 + i] = base_temp + 0.5 * np.sin(2 * np.pi * 0.1 * t) + 0.2 * np.random.randn(seq_len)

    # Battery voltage
    sensor_data[:, 15] = 48.0 - 0.5 * t / t[-1] + 0.1 * np.random.randn(seq_len)

    # IMU (gyro x, y, z and accel x, y, z)
    sensor_data[:, 16:22] = 0.1 * np.random.randn(seq_len, 6)

    # Distance sensors (8 directions)
    for i in range(8):
        sensor_data[:, 22 + i] = 2.0 + 0.5 * np.random.randn(seq_len)

    # Fill remaining dimensions with additional sensor noise
    sensor_data[:, 30:] = 0.05 * np.random.randn(seq_len, input_dim - 30)

    return sensor_data


def generate_collision_incident(seq_len: int, input_dim: int) -> np.ndarray:
    """Generate collision incident sensor data."""

    # Start with normal trajectory
    sensor_data = generate_normal_trajectory(seq_len, input_dim)

    # Collision point (around 70% through the sequence)
    collision_idx = int(seq_len * 0.7)

    # Sudden velocity change
    sensor_data[collision_idx:, 0] *= 0.2  # Sharp deceleration
    sensor_data[collision_idx:, 1] *= 0.2

    # Spike in acceleration
    sensor_data[collision_idx:collision_idx + 10, 3:6] += 5.0 * np.random.randn(10, 3)

    # Motor current spike
    sensor_data[collision_idx:collision_idx + 20, 6:10] += 3.0

    # IMU disturbance
    sensor_data[collision_idx:collision_idx + 30, 16:22] += 2.0 * np.random.randn(30, 6)

    # Distance sensor shows obstacle
    sensor_data[collision_idx - 50:collision_idx, 22] = np.linspace(2.0, 0.1, 50)

    return sensor_data


def generate_hardware_failure(seq_len: int, input_dim: int) -> np.ndarray:
    """Generate hardware failure incident sensor data."""

    sensor_data = generate_normal_trajectory(seq_len, input_dim)

    # Failure point
    failure_idx = int(seq_len * 0.6)

    # One motor fails (current drops)
    failed_motor = np.random.randint(0, 4)
    sensor_data[failure_idx:, 6 + failed_motor] = 0.1 * np.random.randn(seq_len - failure_idx)

    # Temperature spike before failure
    sensor_data[failure_idx - 30:failure_idx, 10 + failed_motor] += np.linspace(0, 15, 30)

    # Velocity degradation
    sensor_data[failure_idx:, 0] *= np.linspace(1.0, 0.3, seq_len - failure_idx)

    # Erratic acceleration
    sensor_data[failure_idx:, 3:6] += 0.5 * np.random.randn(seq_len - failure_idx, 3)

    return sensor_data


def generate_battery_critical(seq_len: int, input_dim: int) -> np.ndarray:
    """Generate battery critical incident sensor data."""

    sensor_data = generate_normal_trajectory(seq_len, input_dim)

    # Rapid voltage drop
    critical_idx = int(seq_len * 0.5)
    sensor_data[critical_idx:, 15] = np.linspace(
        sensor_data[critical_idx, 15],
        30.0,  # Critical voltage
        seq_len - critical_idx
    )

    # Motor currents become unstable
    sensor_data[critical_idx:, 6:10] += 0.5 * np.random.randn(seq_len - critical_idx, 4)

    # Velocity reduction
    sensor_data[critical_idx:, 0:2] *= np.linspace(1.0, 0.2, seq_len - critical_idx)[:, np.newaxis]

    return sensor_data


def generate_sensor_malfunction(seq_len: int, input_dim: int) -> np.ndarray:
    """Generate sensor malfunction incident sensor data."""

    sensor_data = generate_normal_trajectory(seq_len, input_dim)

    # Random sensor starts reporting garbage
    malfunction_idx = int(seq_len * 0.4)
    faulty_sensor = np.random.randint(22, 30)  # One of the distance sensors

    sensor_data[malfunction_idx:, faulty_sensor] = 100.0 * np.random.randn(seq_len - malfunction_idx)

    return sensor_data


def generate_incident(
    incident_id: str,
    event_type: int,
    seq_len: int,
    input_dim: int,
    is_anomaly: bool = False
) -> Dict:
    """Generate a single incident."""

    # Generate sensor data based on event type
    if event_type == 0:  # collision
        sensor_data = generate_collision_incident(seq_len, input_dim)
    elif event_type == 2:  # hardware_failure
        sensor_data = generate_hardware_failure(seq_len, input_dim)
    elif event_type == 4:  # battery_critical
        sensor_data = generate_battery_critical(seq_len, input_dim)
    elif event_type == 6:  # sensor_malfunction
        sensor_data = generate_sensor_malfunction(seq_len, input_dim)
    else:
        # Default: normal or minor incident
        sensor_data = generate_normal_trajectory(seq_len, input_dim)

        # Add some variation based on event type
        if event_type == 1:  # software_error
            error_idx = int(seq_len * 0.5)
            sensor_data[error_idx:error_idx + 20, :] += 0.5 * np.random.randn(20, input_dim)
        elif event_type == 3:  # network_timeout
            timeout_idx = int(seq_len * 0.6)
            sensor_data[timeout_idx:timeout_idx + 10, :] = sensor_data[timeout_idx - 1:timeout_idx, :]

    # Random sequence length variation
    actual_len = np.random.randint(int(seq_len * 0.7), seq_len)
    sensor_data = sensor_data[:actual_len]

    incident_data = {
        'incident_id': incident_id,
        'event_type': event_type,
        'event_name': EVENT_TYPES[event_type],
        'sensor_data': sensor_data.tolist(),
        'is_anomaly': int(is_anomaly),
        'robot_id': f"ROBOT-{np.random.randint(1, 101)}",
        'timestamp': f"2024-{np.random.randint(1, 13):02d}-{np.random.randint(1, 29):02d}T{np.random.randint(0, 24):02d}:{np.random.randint(0, 60):02d}:00Z",
        'metadata': {
            'fleet': f"Fleet-{np.random.randint(1, 11)}",
            'location': np.random.choice(['Warehouse-A', 'Warehouse-B', 'Distribution-Center', 'Factory-Floor']),
            'software_version': f"v{np.random.randint(1, 4)}.{np.random.randint(0, 10)}.{np.random.randint(0, 20)}"
        }
    }

    return incident_data


def generate_dataset(
    output_dir: str,
    num_incidents: int = 1000,
    seq_len: int = 512,
    input_dim: int = 64,
    anomaly_rate: float = 0.3
):
    """Generate full dataset of incidents."""

    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True, parents=True)

    print(f"Generating {num_incidents} incidents...")
    print(f"Output directory: {output_path}")
    print(f"Sequence length: {seq_len}, Input dimension: {input_dim}")
    print(f"Anomaly rate: {anomaly_rate * 100}%")

    for i in tqdm(range(num_incidents)):
        incident_id = f"INC-{i:06d}"

        # Random event type
        event_type = np.random.randint(0, len(EVENT_TYPES))

        # Determine if anomaly
        is_anomaly = np.random.rand() < anomaly_rate

        # High-risk event types are more likely to be anomalies
        if event_type in [0, 2, 4]:  # collision, hardware_failure, battery_critical
            is_anomaly = np.random.rand() < 0.7

        # Generate incident
        incident_data = generate_incident(
            incident_id,
            event_type,
            seq_len,
            input_dim,
            is_anomaly
        )

        # Save to file
        output_file = output_path / f"incident_{i:06d}.json"
        with open(output_file, 'w') as f:
            json.dump(incident_data, f, indent=2)

    print(f"✓ Generated {num_incidents} incidents in {output_path}")

    # Generate summary statistics
    stats = {
        'total_incidents': num_incidents,
        'seq_len': seq_len,
        'input_dim': input_dim,
        'anomaly_rate': anomaly_rate,
        'event_types': EVENT_TYPES
    }

    with open(output_path / 'dataset_stats.json', 'w') as f:
        json.dump(stats, f, indent=2)

    print(f"✓ Saved dataset statistics to {output_path / 'dataset_stats.json'}")


def main():
    parser = argparse.ArgumentParser(description='Generate synthetic incident data')

    parser.add_argument('--output_dir', type=str, default='python/data/incidents',
                       help='Output directory for incident data')
    parser.add_argument('--num_incidents', type=int, default=1000,
                       help='Number of incidents to generate')
    parser.add_argument('--seq_len', type=int, default=512,
                       help='Sequence length')
    parser.add_argument('--input_dim', type=int, default=64,
                       help='Input dimension (number of sensors)')
    parser.add_argument('--anomaly_rate', type=float, default=0.3,
                       help='Rate of anomalous incidents (0.0 to 1.0)')

    args = parser.parse_args()

    generate_dataset(
        args.output_dir,
        args.num_incidents,
        args.seq_len,
        args.input_dim,
        args.anomaly_rate
    )


if __name__ == '__main__':
    main()
