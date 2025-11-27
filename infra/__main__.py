import json
import os
import pulumi
import pulumi_aws as aws


table = aws.dynamodb.Table(
    "items-table",
    attributes=[
        aws.dynamodb.TableAttributeArgs(
            name="id",
            type="S",
        ),
    ],
    hash_key="id",
    billing_mode="PAY_PER_REQUEST",
)


lambda_role = aws.iam.Role(
    "lambda-role",
    assume_role_policy=json.dumps({
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {
                "Service": "lambda.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }]
    }),
)

cloudwatch_policy_attachment = aws.iam.RolePolicyAttachment(
    "lambda-cloudwatch-policy-attachment",
    role=lambda_role.name,
    policy_arn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
)

dynamodb_policy = aws.iam.RolePolicy(
    "lambda-dynamodb-policy",
    role=lambda_role.id,
    policy=table.arn.apply(
        lambda table_arn: json.dumps({
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "dynamodb:PutItem"
                    ],
                    "Resource": table_arn
                }
            ]
        })
    ),
)

lambda_function = aws.lambda_.Function(
    "save-item-lambda",
    role=lambda_role.arn,
    runtime="python3.11",
    handler="handler.lambda_handler",
    code=pulumi.AssetArchive({
        ".": pulumi.FileArchive("../app")
    }),
    timeout=10,
    environment=aws.lambda_.FunctionEnvironmentArgs(
        variables={
            "TABLE_NAME": table.name
        }
    ),
)

rest_api = aws.apigateway.RestApi(
    "items-api",
    description="API para salvar itens no DynamoDB via Lambda",
)

items_resource = aws.apigateway.Resource(
    "items-resource",
    rest_api=rest_api.id,
    parent_id=rest_api.root_resource_id,
    path_part="items",
)

post_method = aws.apigateway.Method(
    "items-post-method",
    rest_api=rest_api.id,
    resource_id=items_resource.id,
    http_method="POST",
    authorization="NONE",
)

post_integration = aws.apigateway.Integration(
    "items-post-integration",
    rest_api=rest_api.id,
    resource_id=items_resource.id,
    http_method=post_method.http_method,
    integration_http_method="POST",
    type="AWS_PROXY",
    uri=lambda_function.invoke_arn,
)

deployment = aws.apigateway.Deployment(
    "items-api-deployment",
    rest_api=rest_api.id,
    triggers={

        "redeploy-hash": lambda_function.version,
    },
    opts=pulumi.ResourceOptions(depends_on=[post_integration]),
)

stage = aws.apigateway.Stage(
    "items-api-stage",
    rest_api=rest_api.id,
    deployment=deployment.id,
    stage_name="dev",
)

lambda_permission = aws.lambda_.Permission(
    "apigw-lambda-permission",
    action="lambda:InvokeFunction",
    function=lambda_function.name,
    principal="apigateway.amazonaws.com",
    source_arn=rest_api.execution_arn.apply(
        lambda execution_arn: f"{execution_arn}/*/*"
    ),
)

api_url = pulumi.Output.concat(
    "https://",
    rest_api.id,
    ".execute-api.",
    aws.get_region().name,
    ".amazonaws.com/",
    stage.stage_name,
    "/items",
)

pulumi.export("api_url", api_url)
pulumi.export("dynamodb_table_name", table.name)
pulumi.export("lambda_name", lambda_function.name)
