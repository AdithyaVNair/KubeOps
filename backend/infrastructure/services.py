import os
from decimal import Decimal
import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError

from .models import CloudInstance

HOURLY_COST_ESTIMATES_USD = {
    't2.micro': Decimal('0.0116'),
    't3.micro': Decimal('0.0104'),
    't3.small': Decimal('0.0208'),
}


def is_aws_configured() -> bool:
    return bool(
        os.environ.get('AWS_PROFILE', '').strip()
        or (os.environ.get('AWS_ACCESS_KEY_ID', '').strip() and os.environ.get('AWS_SECRET_ACCESS_KEY', '').strip())
    )


def sync_ec2_instances(region: str | None = None) -> dict:
    """
    Queries AWS EC2 via boto3 and reconciles CloudInstance records in MySQL.
    Never fabricates instances when AWS credentials are missing or invalid.
    """
    target_region = region or os.environ.get('AWS_REGION', 'us-east-1')

    try:
        ec2 = boto3.client('ec2', region_name=target_region)
        response = ec2.describe_instances(
            Filters=[
                {'Name': 'instance-state-name', 'Values': ['pending', 'running', 'stopping', 'stopped']}
            ]
        )
    except NoCredentialsError:
        return {
            'ok': False,
            'error': 'AWS credentials not configured. Set AWS_PROFILE or AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY in environment.',
            'synced_count': 0,
        }
    except (ClientError, BotoCoreError) as exc:
        return {
            'ok': False,
            'error': f'AWS EC2 API error: {str(exc)}',
            'synced_count': 0,
        }

    seen_ids: set[str] = set()
    synced_count = 0

    for reservation in response.get('Reservations', []):
        for inst in reservation.get('Instances', []):
            instance_id = inst['InstanceId']
            seen_ids.add(instance_id)
            tags = {t['Key']: t['Value'] for t in inst.get('Tags', [])}
            name = tags.get('Name', instance_id)
            itype = inst.get('InstanceType', 'unknown')
            az = inst.get('Placement', {}).get('AvailabilityZone', '')
            state = inst.get('State', {}).get('Name', 'unknown')

            CloudInstance.objects.update_or_create(
                instance_id=instance_id,
                defaults={
                    'name': name,
                    'provider': 'aws',
                    'instance_type': itype,
                    'region': target_region,
                    'availability_zone': az,
                    'public_ip': inst.get('PublicIpAddress'),
                    'private_ip': inst.get('PrivateIpAddress'),
                    'state': state,
                    'estimated_hourly_usd': HOURLY_COST_ESTIMATES_USD.get(itype),
                },
            )
            synced_count += 1

    # Mark instances no longer active in AWS as terminated
    if seen_ids:
        CloudInstance.objects.filter(region=target_region).exclude(instance_id__in=seen_ids).update(state='terminated')
    else:
        CloudInstance.objects.filter(region=target_region).update(state='terminated')

    return {
        'ok': True,
        'region': target_region,
        'synced_count': synced_count,
    }
