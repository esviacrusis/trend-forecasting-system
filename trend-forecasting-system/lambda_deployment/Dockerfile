FROM public.ecr.aws/lambda/python:3.13

COPY requirements-lambda.txt ${LAMBDA_TASK_ROOT}/
RUN pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements-lambda.txt \
    --target ${LAMBDA_TASK_ROOT}

COPY lambda_handler.py ${LAMBDA_TASK_ROOT}/
COPY model_pipeline_common.py ${LAMBDA_TASK_ROOT}/

CMD ["lambda_handler.lambda_handler"]
