
#!/usr/bin/env python3
import aws_cdk as cdk
from stacks.vpc_stack import VpcStack
from stacks.eks_stack import EksStack
from stacks.db_stack import DatabaseStack

app = cdk.App()
env = cdk.Environment(account='123456789012', region='us-east-1')

vpc_stack = VpcStack(app, "TrendFusion-VPC", env=env)
db_stack = DatabaseStack(app, "TrendFusion-DB", vpc=vpc_stack.vpc, env=env)
eks_stack = EksStack(app, "TrendFusion-EKS", vpc=vpc_stack.vpc, env=env)

app.synth()
