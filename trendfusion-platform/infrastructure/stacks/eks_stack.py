from aws_cdk import (
    Stack,
    aws_eks as eks,
    aws_ec2 as ec2,
    aws_iam as iam
)
from constructs import Construct

class EksStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, vpc: ec2.Vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.cluster = eks.Cluster(
            self, "TrendFusionCluster",
            version=eks.KubernetesVersion.V1_28,
            vpc=vpc,
            default_capacity=0,
            vpc_subnets=[ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS)],
            endpoint_access=eks.EndpointAccess.PUBLIC_AND_PRIVATE
        )

        # Optimization: Managed Node Group with Spot Instances (Cost Saving)
        self.cluster.add_nodegroup_capacity(
            "TrendFusionSpotNodes",
            instance_types=[ec2.InstanceType("t3.medium")],
            min_size=2,
            max_size=5,
            capacity_type=eks.CapacityType.SPOT, # 70% cheaper than On-Demand
        )

        # Optimization: OIDC Provider for IRSA (Identity Access Management)
        # This allows K8s pods to assume AWS Roles safely.
        self.oidc_provider = self.cluster.open_id_connect_provider